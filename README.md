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

<img src="docs/assets/example.png" alt="The example CV, compiled by SleepyTeX" width="560">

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

Edit `example/main.tex` and save. To switch theme, uncomment a different `\colortheme{...}` line.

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

## 🎨 The example: a themeable CV

`example/` holds a one-page CV for a fictional person, built with `sleepycv.cls`. It shows off what
the preview is good at, and you can use it as a starting point for your own.

<table>
  <tr>
    <td width="33%"><img src="docs/assets/theme-origin-redux.png" alt="origin-redux theme"></td>
    <td width="33%"><img src="docs/assets/theme-catppuccin-mocha.png" alt="catppuccin-mocha theme"></td>
    <td width="33%"><img src="docs/assets/theme-forest.png" alt="forest theme"></td>
  </tr>
  <tr>
    <td align="center"><code>origin-redux</code></td>
    <td align="center"><code>catppuccin-mocha</code></td>
    <td align="center"><code>forest</code></td>
  </tr>
  <tr>
    <td width="33%"><img src="docs/assets/theme-rose-pine-dawn.png" alt="rose-pine-dawn theme"></td>
    <td width="33%"><img src="docs/assets/theme-dracula.png" alt="dracula theme"></td>
    <td width="33%"><img src="docs/assets/theme-sandstone.png" alt="sandstone theme"></td>
  </tr>
  <tr>
    <td align="center"><code>rose-pine-dawn</code></td>
    <td align="center"><code>dracula</code></td>
    <td align="center"><code>sandstone</code></td>
  </tr>
</table>

Eleven themes ship in `example/themes/`:

| Theme              | Look                                                          |
| ------------------ | ------------------------------------------------------------- |
| `origin`           | deep blue on a light grey sidebar (the default)               |
| `origin-redux`     | origin refined: deep blue, cool blue-grey sidebar, slate text |
| `catppuccin-mocha` | dark: Catppuccin Mocha's mauve and blue                       |
| `catppuccin-latte` | light: Catppuccin Latte's mauve and blue                      |
| `dracula`          | dark: Dracula's purple and pink                               |
| `overcast`         | light: soft greys with light blue accents                     |
| `monochrome`       | strictly black and white; unfilled skill dots become outlines |
| `solarized-light`  | cream background, blue and cyan, orange section headings      |
| `forest`           | deep green on white, sage sidebar                             |
| `rose-pine-dawn`   | light: Rosé Pine Dawn's muted rose and pine teal              |
| `sandstone`        | light: terracotta on cream, warm sand sidebar                 |

Every theme defines the same color names, each commented with what it colors. To make your own,
copy a theme to `example/themes/<name>.tex`, change the values, and select it with
`\colortheme{<name>}`.

<details>
<summary><b>Writing the CV: the commands</b></summary>

All content is in `example/main.tex`, in page order.

```latex
% sidebar: portrait, name and contact rows (drawn in the order written)
\cvprofilepic{img/portrait.png}
\cvname{Jordan Avery}
\cvphone{+1 (555) 010-0199}
\cvaddress{jordan.avery@example.com}           % envelope icon
\cvlinkedin{<url>}{<display text>}
\cvgithub{<url>}{<display text>}
\cvpersonal{<url>}{<display text>}             % globe icon

% sidebar sections, inside \addtofrontsidebar{...}
\profilesection{Languages}
\pointskill{\faCode}{Python}{5}                % icon, name, level 0–5
\skill{\faCloud}{Cloud infrastructure}         % icon, text

% main column
\cvsection{Experience}
\begin{cvtable}
  \cvitem{<logo>}{<title>}{<right-aligned subtitle>}{<description>}
\end{cvtable}

\certcell{<issuer>}{<name>}                    % two per row in a tabular, separated by &
\cvsignature{<url>}                            % footer: "Updated: <today>" and a source link
```

Icons are [FontAwesome 4](https://fontawesome.com/v4/icons/) via the `fontawesome` package
(`\faCode`, `\faDatabase`, ...). For a logo, use `\monogram{AB}` (a theme-colored badge, defined
in `main.tex`) or an image: `\includegraphics[width=1.1cm]{img/logo.png}`. Escape `&`, `%` and `#`
as `\&`, `\%` and `\#`.

</details>

## 🧑‍💻 Editing in VS Code

The container is all you need, but `.vscode/settings.json` also configures
[LaTeX Workshop](https://marketplace.visualstudio.com/items?itemName=James-Yu.latex-workshop) for
a local TeX install (MacTeX, TeX Live): build on save, PDF in a tab, and SyncTeX jumps between
source and PDF. Its output goes to `build/`, which is git-ignored and ignored by the previewer.

## 🗂️ Layout

```text
previewer/            the image: Dockerfile, server.py, static/index.html
example/              the example document
  main.tex            content
  sleepycv.cls        layout
  themes/             color themes
  img/portrait.png    placeholder portrait
docker-compose.yml    previews example/
.github/workflows/    builds and publishes the image
```

## 🙏 Credits

`sleepycv.cls` is derived from [FortySecondsCV](https://github.com/PandaScience/FortySecondsCV)
by René Wirnata (MIT). The image is built on [`texlive/texlive`](https://hub.docker.com/r/texlive/texlive)
and reads PDFs with [PyMuPDF](https://pymupdf.readthedocs.io/).

## 📄 License

[MIT][license].

[license]: LICENSE
[dockerhub]: https://hub.docker.com/r/sleepyboy/sleepytex
[actions]: https://github.com/anthonybench/sleepytex/actions/workflows/docker.yml
