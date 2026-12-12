<div align="center">

<img src="docs/assets/logo.svg" alt="SleepyTeX logo" width="96" height="96">

# SleepyTeX

### Overleaf's edit-and-preview loop, on your own machine.

A portable LaTeX environment in one container. Mount any LaTeX project, edit it in whatever
editor you like, and watch the PDF rebuild in your browser every time you save.

[![License: MIT](https://img.shields.io/badge/license-MIT-cba6f7?style=flat-square&labelColor=1e1e2e)][license]
[![Docker pulls](https://img.shields.io/docker/pulls/sleepyboy/sleepytex?style=flat-square&logo=docker&logoColor=89b4fa&color=89b4fa&labelColor=1e1e2e)][dockerhub]
[![Image size](https://img.shields.io/docker/image-size/sleepyboy/sleepytex/latest?style=flat-square&logo=docker&logoColor=74c7ec&color=74c7ec&labelColor=1e1e2e&label=image)][dockerhub]
[![Docker build](https://img.shields.io/github/actions/workflow/status/anthonybench/sleepytex/docker.yml?branch=main&style=flat-square&logo=githubactions&logoColor=a6e3a1&labelColor=1e1e2e&label=build)][actions]
[![TeX Live](https://img.shields.io/badge/TeX%20Live-full-f9e2af?style=flat-square&logo=latex&logoColor=f9e2af&labelColor=1e1e2e)](https://tug.org/texlive/)
[![amd64 + arm64](https://img.shields.io/badge/arch-amd64%20%2B%20arm64-fab387?style=flat-square&labelColor=1e1e2e)][dockerhub]

<img src="docs/assets/example.png" alt="The first page of the example document, compiled by SleepyTeX" width="560">

</div>

## ✨ Features

|     |                                                                                                                       |
| --- | --------------------------------------------------------------------------------------------------------------------- |
| 📦  | **Everything included.** Full TeX Live, the same distribution Overleaf uses. No `tlmgr install`, no missing packages. |
| ⚡  | **Live preview.** Save a file and the PDF rebuilds and refreshes in the browser. No reload button.                    |
| 🧭  | **Readable errors.** Compile errors are listed by file and line, beside the preview.                                  |
| 🎨  | **Color palette.** Every color drawn in the PDF, labeled with the `\definecolor` name it came from.                   |
| 📊  | **Counts and metadata.** Word count (`texcount` and extracted PDF text), page size, file size and PDF metadata.       |
| 💾  | **Export.** One button saves the PDF, using your browser's native Save dialog where it has one.                       |
| 🔒  | **Read-only.** Your project is mounted read-only. Build files stay inside the container and never clutter your repo.  |
| 🐳  | **Any machine.** One image for Intel and Apple Silicon. Nothing to install but Docker.                                |

<p align="center">
  <img src="docs/assets/previewer-panel.png" alt="The preview side panel: export button, word count, color palette and metadata" width="300"><br>
  <b>The side panel</b>, next to the live PDF
</p>

## 🚀 Quick start

### Your own project

Run this from the folder that holds your `.tex` files:

```sh
docker run -d --name sleepytex \
  -p 127.0.0.1:8080:8080 \
  -v "$PWD":/doc:ro \
  -e MAIN_TEX=main.tex \
  sleepyboy/sleepytex:latest
```

Open <http://localhost:8080>, then edit and save. The first pull is large (full TeX Live is
several GB); after that it starts in seconds.

### The example

```sh
git clone https://github.com/anthonybench/sleepytex.git
cd sleepytex
docker compose up -d       # then open http://localhost:8080
```

Edit `example/main.tex` and save. Try changing `accent` in the palette at the top of the file.

## ⚙️ Configuration

All settings are environment variables.

| Variable       | Default    | Meaning                                                                  |
| -------------- | ---------- | ------------------------------------------------------------------------ |
| `MAIN_TEX`     | `main.tex` | The root document, relative to the mounted folder.                       |
| `LATEX_ENGINE` | `pdflatex` | `pdflatex`, `xelatex` or `lualatex`.                                     |
| `EXPORT_NAME`  | _(empty)_  | Suggested name in the Export dialog. Empty = derived from the PDF title. |
| `POLL_SECONDS` | `0.4`      | How often to check for changes.                                          |
| `PORT`         | `8080`     | The port inside the container.                                           |

A `.latexmkrc` in your project is honored, since builds run through `latexmk`.

```sh
docker compose logs -f     # watch builds
docker compose down        # stop
```

## 📐 The example: the brachistochrone

`example/main.tex` is a three-page illustrated essay on a famous problem: which curve carries a
sliding bead from one point to another in the least time? It poses the problem, solves it with
Bernoulli's light-ray argument, checks the result with the calculus of variations, and races the
cycloid against the straight line.

<table>
  <tr>
    <td width="33%"><img src="docs/assets/page-1.png" alt="Page 1: the problem and Bernoulli's idea"></td>
    <td width="33%"><img src="docs/assets/page-2.png" alt="Page 2: refraction figure and the calculus of variations"></td>
    <td width="33%"><img src="docs/assets/page-3.png" alt="Page 3: the cycloid, the race and the coda"></td>
  </tr>
  <tr>
    <td align="center"><b>The problem</b></td>
    <td align="center"><b>The derivation</b></td>
    <td align="center"><b>The cycloid and the race</b></td>
  </tr>
</table>

It's a small tour of what full TeX Live gives you without installing anything:

- **Typography:** Libertinus text and math with `microtype`, and headings styled with `titlesec`.
- **Math:** `amsmath` and `mathtools` for numbered equations, cross-references and a variational derivation.
- **Figures:** three TikZ drawings, including a cycloid plotted from its parametric equations and a rolling-circle construction.
- **Boxes and tables:** `tcolorbox` for the problem and solution, `booktabs` for the race results.
- **A named palette:** every color is a `\definecolor` at the top of the file, so the preview's palette panel labels each one.

Delete it and write your own, or point `MAIN_TEX` somewhere else.

## 🧑‍💻 Editing in VS Code

The container is all you need, but `.vscode/settings.json` also configures
[LaTeX Workshop](https://marketplace.visualstudio.com/items?itemName=James-Yu.latex-workshop) for
a local TeX install (MacTeX, TeX Live): build on save, PDF in a tab, and SyncTeX jumps between
source and PDF. Its output goes to `build/`, which is git-ignored and ignored by the previewer.

## 🗂️ Layout

```text
previewer/            the image: Dockerfile, server.py, static/index.html
example/main.tex      the example document
docker-compose.yml    previews example/
.github/workflows/    builds and publishes the image
```

## 🙏 Credits

The image is built on [`texlive/texlive`](https://hub.docker.com/r/texlive/texlive)
and reads PDFs with [PyMuPDF](https://pymupdf.readthedocs.io/).

## 📄 License

[MIT][license].

[license]: LICENSE
[dockerhub]: https://hub.docker.com/r/sleepyboy/sleepytex
[actions]: https://github.com/anthonybench/sleepytex/actions/workflows/docker.yml
