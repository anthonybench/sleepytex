# SleepyTeX: full TeX Live (the distribution Overleaf compiles with) plus a
# live-preview server. Mount any LaTeX project at /doc and open port 8080.
FROM texlive/texlive:latest

LABEL org.opencontainers.image.title="SleepyTeX" \
      org.opencontainers.image.description="A portable LaTeX environment with a live, Overleaf-style preview in the browser" \
      org.opencontainers.image.source="https://github.com/anthonybench/sleepytex" \
      org.opencontainers.image.licenses="MIT"

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv \
 && rm -rf /var/lib/apt/lists/*

# PyMuPDF reads the built PDF: metadata, extracted text, and the colors drawn.
RUN python3 -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir pymupdf==1.25.5

WORKDIR /app
COPY server.py /app/server.py
COPY static /app/static

ENV SRC_DIR=/doc \
    OUT_DIR=/build \
    MAIN_TEX=main.tex \
    LATEX_ENGINE=pdflatex \
    PORT=8080 \
    PYTHONUNBUFFERED=1

EXPOSE 8080
CMD ["/opt/venv/bin/python", "/app/server.py"]
