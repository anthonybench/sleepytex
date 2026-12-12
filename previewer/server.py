#!/usr/bin/env python3
"""SleepyTeX: a local, containerized stand-in for Overleaf.

Watches the mounted LaTeX project, rebuilds with latexmk whenever a file
changes, and serves a preview UI. Connected browsers are told about new builds
over Server-Sent Events, so the page updates without a manual refresh.
"""
import json
import os
import re
import subprocess
import threading
import time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import fitz  # PyMuPDF

SRC = Path(os.environ.get("SRC_DIR", "/doc"))
OUT = Path(os.environ.get("OUT_DIR", "/build"))
MAIN = os.environ.get("MAIN_TEX", "main.tex")
# latexmk flag per engine; anything unknown falls back to pdfLaTeX.
ENGINES = {"pdflatex": "-pdf", "xelatex": "-pdfxe", "lualatex": "-pdflua"}
ENGINE = os.environ.get("LATEX_ENGINE", "pdflatex").strip().lower()
if ENGINE not in ENGINES:
    print(f"unknown LATEX_ENGINE {ENGINE!r}; using pdflatex", flush=True)
    ENGINE = "pdflatex"
PORT = int(os.environ.get("PORT", "8080"))
EXPORT_NAME = os.environ.get("EXPORT_NAME", "").strip()
POLL_SECONDS = float(os.environ.get("POLL_SECONDS", "0.4"))
STATIC = Path(__file__).parent / "static"

IGNORE_DIRS = {".git", "build", "previewer", "node_modules", ".vscode", ".claude"}
IGNORE_SUFFIXES = (
    ".aux", ".log", ".fls", ".fdb_latexmk", ".out", ".toc", ".synctex.gz",
    ".xdv", ".bbl", ".blg", ".swp", "~",
)
IGNORE_NAMES = {".DS_Store", Path(MAIN).with_suffix(".pdf").name}


# ─── shared state ────────────────────────────────────────────────────────────

class State:
    def __init__(self):
        self.cond = threading.Condition()
        self.version = 0          # bumps on every state change (SSE trigger)
        self.pdf_version = 0      # bumps only when a new PDF is available
        self.pdf_bytes = b""
        self.info = {"state": "starting", "main": MAIN, "engine": ENGINE}

    def publish(self, pdf_bytes=None, **info):
        with self.cond:
            if pdf_bytes is not None:
                self.pdf_bytes = pdf_bytes
                self.pdf_version += 1
            self.info.update(info)
            self.version += 1
            self.cond.notify_all()

    def snapshot(self):
        with self.cond:
            return {**self.info, "version": self.version,
                    "pdf_version": self.pdf_version}


STATE = State()
REBUILD = threading.Event()


# ─── file watching ───────────────────────────────────────────────────────────

def scan():
    """Map each watched file to (mtime, size). Polling works reliably across the
    Docker Desktop bind mount, where inotify events are not guaranteed."""
    files = {}
    for root, dirs, names in os.walk(SRC):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for name in names:
            if name in IGNORE_NAMES or name.endswith(IGNORE_SUFFIXES):
                continue
            path = os.path.join(root, name)
            try:
                st = os.stat(path)
            except FileNotFoundError:
                continue
            files[path] = (st.st_mtime_ns, st.st_size)
    return files


def watch():
    last = scan()
    while True:
        time.sleep(POLL_SECONDS)
        if scan() == last:
            continue
        # Let editors finish multi-step saves before building.
        time.sleep(0.15)
        current = scan()
        changed = sorted(os.path.relpath(p, SRC) for p in set(current) | set(last)
                         if current.get(p) != last.get(p))
        last = current
        print(f"change detected: {', '.join(changed)}", flush=True)
        REBUILD.set()


# ─── building ────────────────────────────────────────────────────────────────

LOG_ERROR = re.compile(r"^(?:\./)?(?P<file>[^:\n]+\.(?:tex|cls|sty)):(?P<line>\d+): (?P<msg>.+)$")


def parse_log(log_text):
    errors = []
    lines = log_text.splitlines()
    for i, line in enumerate(lines):
        m = LOG_ERROR.match(line)
        if m:
            context = " ".join(l.strip() for l in lines[i + 1:i + 3] if l.strip())
            errors.append({"file": os.path.basename(m["file"]), "line": int(m["line"]),
                           "message": m["msg"].strip(), "context": context})
        elif line.startswith("! ") and not (errors and errors[-1]["message"] == line[2:].strip()):
            errors.append({"file": None, "line": None, "message": line[2:].strip(), "context": ""})
    warnings = sum(1 for l in lines if re.match(r"^(LaTeX|Package \w+) Warning", l))
    overfull = sum(1 for l in lines if l.startswith(("Overfull", "Underfull")))
    # The same error is echoed once per latexmk pass; keep the first of each.
    seen, unique = set(), []
    for e in errors:
        key = (e["file"], e["line"], e["message"])
        if key not in seen:
            seen.add(key)
            unique.append(e)
    return unique[:25], warnings, overfull


def texcount_words():
    try:
        r = subprocess.run(
            ["texcount", "-inc", "-sum", "-1", "-utf8", "-q", MAIN],
            cwd=SRC, capture_output=True, text=True, timeout=30,
        )
        m = re.search(r"\d+", r.stdout)
        return int(m.group()) if m else None
    except Exception as exc:
        print(f"texcount failed: {exc}", flush=True)
        return None


def build_loop():
    OUT.mkdir(parents=True, exist_ok=True)
    pdf_path = OUT / Path(MAIN).with_suffix(".pdf").name
    log_path = OUT / Path(MAIN).with_suffix(".log").name
    while True:
        REBUILD.wait()
        REBUILD.clear()
        prev_state = STATE.snapshot()["state"]
        STATE.publish(state="building")
        started = time.time()
        before = pdf_path.stat().st_mtime if pdf_path.exists() else 0
        try:
            proc = subprocess.run(
                ["latexmk", ENGINES[ENGINE], "-f", "-interaction=nonstopmode",
                 "-file-line-error", f"-outdir={OUT}", MAIN],
                cwd=SRC, capture_output=True, text=True, timeout=180,
            )
            exit_code, timed_out = proc.returncode, False
        except subprocess.TimeoutExpired:
            exit_code, timed_out = -1, True
        duration = time.time() - started

        # latexmk hashes inputs; a save without content changes is a no-op.
        fresh = pdf_path.exists() and pdf_path.stat().st_mtime > before
        if not timed_out and not fresh and "Nothing to do for" in proc.stdout + proc.stderr:
            STATE.publish(state=prev_state)
            print("no content changes; nothing rebuilt", flush=True)
            continue

        log_text = log_path.read_text(errors="replace") if log_path.exists() else ""
        errors, warnings, overfull = parse_log(log_text)
        if timed_out:
            errors.insert(0, {"file": None, "line": None, "context": "",
                              "message": "Build timed out after 180 s"})

        info = {
            "state": "error" if errors or exit_code != 0 else "ok",
            "built_at": time.time(),
            "duration": round(duration, 2),
            "errors": errors,
            "warnings": warnings,
            "overfull": overfull,
            "log_tail": "\n".join(log_text.splitlines()[-40:]) if errors else "",
            "pdf_fresh": fresh,
        }
        if fresh:
            pdf = pdf_path.read_bytes()
            try:
                info.update(analyze_pdf(pdf))
            except Exception as exc:
                print(f"pdf analysis failed: {exc}", flush=True)
            info["words_texcount"] = texcount_words()
            STATE.publish(pdf_bytes=pdf, **info)
        else:
            STATE.publish(**info)
        print(f"build {info['state']} in {duration:.1f}s "
              f"({len(errors)} errors, fresh pdf: {fresh})", flush=True)


# ─── PDF analysis ────────────────────────────────────────────────────────────

def to_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c * 255))):02X}" for c in rgb)


def norm_color(c):
    """PyMuPDF reports gray, RGB, or CMYK tuples depending on the operator."""
    if c is None:
        return None
    if len(c) == 1:
        return (c[0],) * 3
    if len(c) == 4:
        cy, m, y, k = c
        return ((1 - cy) * (1 - k), (1 - m) * (1 - k), (1 - y) * (1 - k))
    return tuple(c[:3])


def analyze_pdf(pdf):
    doc = fitz.open(stream=pdf, filetype="pdf")
    usage = defaultdict(lambda: {"text": 0, "fill": 0, "stroke": 0})
    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())
        for d in page.get_drawings():
            if d.get("fill") is not None and (d.get("fill_opacity") or 1) > 0:
                usage[to_hex(norm_color(d["fill"]))]["fill"] += 1
            if d.get("color") is not None and (d.get("stroke_opacity") or 1) > 0:
                usage[to_hex(norm_color(d["color"]))]["stroke"] += 1
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if span.get("alpha", 255) == 0 or not span["text"].strip():
                        continue
                    usage[f"#{span['color']:06X}"]["text"] += 1

    names = source_color_names()
    colors = []
    for hex_, counts in usage.items():
        rgb = tuple(int(hex_[i:i + 2], 16) for i in (1, 3, 5))
        matched = [n for n, v in names.items()
                   if all(abs(a - b) <= 2 for a, b in zip(rgb, v))]
        colors.append({"hex": hex_, "names": matched, **counts,
                       "total": sum(counts.values())})
    colors.sort(key=lambda c: -c["total"])

    text = "\n".join(text_parts)
    words_pdf = sum(1 for tok in text.split() if re.search(r"\w", tok))

    page = doc[0] if doc.page_count else None
    meta = {k: v for k, v in (doc.metadata or {}).items() if v}
    result = {
        "size_bytes": len(pdf),
        "pages": doc.page_count,
        "page_size_mm": [round(page.rect.width * 25.4 / 72), round(page.rect.height * 25.4 / 72)]
        if page else None,
        "metadata": meta,
        "words_pdf": words_pdf,
        "colors": colors,
    }
    title = meta.get("title", "")
    if EXPORT_NAME:
        result["export_name"] = EXPORT_NAME if EXPORT_NAME.endswith(".pdf") else EXPORT_NAME + ".pdf"
    elif title:
        result["export_name"] = re.sub(r"\s+", "_", re.sub(r"[^\w\- ]+", "", title)).strip("_") + ".pdf"
    else:
        result["export_name"] = Path(MAIN).with_suffix(".pdf").name
    return result


# ─── color names from source ─────────────────────────────────────────────────

XCOLOR_BASE = {
    "red": (1, 0, 0), "green": (0, 1, 0), "blue": (0, 0, 1), "cyan": (0, 1, 1),
    "magenta": (1, 0, 1), "yellow": (1, 1, 0), "black": (0, 0, 0), "white": (1, 1, 1),
    "gray": (.5, .5, .5), "darkgray": (.25, .25, .25), "lightgray": (.75, .75, .75),
    "brown": (.75, .5, .25), "lime": (.75, 1, 0), "olive": (.5, .5, 0),
    "orange": (1, .5, 0), "pink": (1, .75, .75), "purple": (.75, 0, .25),
    "teal": (0, .5, .5), "violet": (.5, 0, .5),
}
DEFINECOLOR = re.compile(r"\\definecolor\{([^}]+)\}\{(HTML|rgb|RGB|gray)\}\{([^}]+)\}")
COLORLET = re.compile(r"\\colorlet\{([^}]+)\}\{([^}]+)\}")


def strip_comments(tex):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in tex.splitlines())


def source_color_names():
    """Resolve every \\definecolor / \\colorlet in the project to 0-255 RGB so the
    palette can label PDF colors with the names they were written as."""
    defined, lets = {}, {}
    # Every file in themes/ defines the same names; read only the selected one.
    main_tex = strip_comments((SRC / MAIN).read_text(errors="replace"))
    picked = re.findall(r"\\colortheme\{([^}]+)\}", main_tex)
    theme = picked[-1].strip() if picked else "origin"
    for path in sorted(SRC.glob("*.cls")) + sorted(SRC.glob("*.sty")) + sorted(SRC.rglob("*.tex")):
        parts = path.relative_to(SRC).parts
        if any(part in IGNORE_DIRS for part in parts):
            continue
        if parts[0] == "themes" and path.stem != theme:
            continue
        tex = strip_comments(path.read_text(errors="replace"))
        for name, model, spec in DEFINECOLOR.findall(tex):
            try:
                if model == "HTML":
                    v = tuple(int(spec.strip()[i:i + 2], 16) / 255 for i in (0, 2, 4))
                elif model == "gray":
                    v = (float(spec),) * 3
                else:
                    parts = [float(x) for x in spec.split(",")]
                    v = tuple(p / 255 for p in parts) if model == "RGB" else tuple(parts)
                defined.setdefault(name, v)
            except ValueError:
                pass
        for name, expr in COLORLET.findall(tex):
            lets.setdefault(name, expr.replace(" ", ""))

    def resolve(expr, depth=0):
        if depth > 20 or expr.startswith("-"):
            return None
        if expr in defined:
            return defined[expr]
        if expr in XCOLOR_BASE:
            return XCOLOR_BASE[expr]
        if expr in lets:
            return resolve(lets[expr], depth + 1)
        parts = expr.split("!")
        if len(parts) < 2:
            return None
        cur = resolve(parts[0], depth + 1)
        i = 1
        while cur is not None and i < len(parts):
            try:
                pct = float(parts[i]) / 100
            except ValueError:
                return None
            other = resolve(parts[i + 1], depth + 1) if i + 1 < len(parts) else (1, 1, 1)
            if other is None:
                return None
            cur = tuple(pct * a + (1 - pct) * b for a, b in zip(cur, other))
            i += 2
        return cur

    out = {}
    for name in list(defined) + list(lets) + list(XCOLOR_BASE):
        v = resolve(name)
        if v is not None and name not in out:
            out[name] = tuple(round(c * 255) for c in v)
    return out


# ─── HTTP ────────────────────────────────────────────────────────────────────

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_body(self, body, content_type, extra=None):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self.send_body((STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif path == "/pdf":
            with STATE.cond:
                pdf = STATE.pdf_bytes
                name = STATE.info.get("export_name", "document.pdf")
            if not pdf:
                self.send_error(404, "No PDF built yet")
                return
            self.send_body(pdf, "application/pdf",
                           {"Content-Disposition": f'inline; filename="{name}"'})
        elif path == "/api/status":
            self.send_body(json.dumps(STATE.snapshot()).encode(), "application/json")
        elif path == "/events":
            self.stream_events()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/api/rebuild":
            REBUILD.set()
            self.send_body(b"{}", "application/json")
        else:
            self.send_error(404)

    def stream_events(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        seen = -1
        try:
            while True:
                with STATE.cond:
                    STATE.cond.wait_for(lambda: STATE.version != seen, timeout=15)
                    changed = STATE.version != seen
                if changed:
                    snap = STATE.snapshot()
                    seen = snap["version"]
                    self.wfile.write(f"data: {json.dumps(snap)}\n\n".encode())
                else:
                    self.wfile.write(b": keepalive\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    threading.Thread(target=watch, daemon=True).start()
    threading.Thread(target=build_loop, daemon=True).start()
    REBUILD.set()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    server.daemon_threads = True
    print(f"sleepytex on http://localhost:{PORT}  (watching {SRC / MAIN}, engine {ENGINE})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
