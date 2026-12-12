"""Check README.md's relative links, and render a copy for Docker Hub.

GitHub resolves relative links in a README; Docker Hub does not. The README
therefore keeps relative links, and this script rewrites them to absolute
GitHub URLs (images to raw.githubusercontent.com, everything else to the blob
view) for the copy that is pushed to Docker Hub.

Usage:
    python .github/scripts/readme_links.py check
    python .github/scripts/readme_links.py render <owner/repo> <branch> <output.md>
"""

from __future__ import annotations

import re
import sys
from collections.abc import Callable
from pathlib import Path

README_PATH = Path("README.md")
IMAGE_SUFFIX = re.compile(r"\.(png|gif|svg|jpe?g|webp)$", re.IGNORECASE)
ABSOLUTE = re.compile(r"^(https?:|mailto:|#|/)")

# Every place a URL can appear in the README, as (pattern, url group index).
URL_PATTERNS = [
    re.compile(r'((?:src|href)=")([^"]+)(")'),  # HTML attributes
    re.compile(r"(\]\()([^)\s]+)(\))"),  # inline [text](url) and ![alt](url)
    re.compile(r"^(\[[^\]]+\]:\s+)(\S+)()", re.MULTILINE),  # reference [name]: url
]


def isRelative(url: str) -> bool:
    """Report whether a URL is relative to the repository.

    Parameters:
        url: The URL as written.

    Returns:
        ``True`` for repository-relative paths.
    """

    return not ABSOLUTE.match(url)


def rewriteUrls(text: str, rewrite: Callable[[str], str]) -> str:
    """Apply ``rewrite`` to every URL in the README text.

    Parameters:
        text: The README text.
        rewrite: Maps a URL to its replacement.

    Returns:
        The rewritten text.
    """

    for pattern in URL_PATTERNS:
        text = pattern.sub(lambda match: match[1] + rewrite(match[2]) + match[3], text)
    return text


def check() -> int:
    """Fail when a relative README link points at a file that does not exist.

    Returns:
        The process exit code.
    """

    missing: list[str] = []

    def record(url: str) -> str:
        path = url.split("#", 1)[0]
        if isRelative(url) and path and not Path(path).exists():
            missing.append(url)
        return url

    rewriteUrls(README_PATH.read_text(encoding="utf-8"), record)
    for url in missing:
        print(f"README.md links to a missing file: {url}", file=sys.stderr)
    if not missing:
        print("README.md: every relative link resolves.")
    return 1 if missing else 0


def render(repository: str, branch: str, output_path: Path) -> int:
    """Write the README with relative links made absolute.

    Parameters:
        repository: ``owner/repo`` on GitHub.
        branch: The branch the links point at.
        output_path: Where to write the rendered README.

    Returns:
        The process exit code.
    """

    raw_base = f"https://raw.githubusercontent.com/{repository}/{branch}/"
    blob_base = f"https://github.com/{repository}/blob/{branch}/"

    def absolute(url: str) -> str:
        if not isRelative(url):
            return url
        path = url.split("#", 1)[0]
        return (raw_base if IMAGE_SUFFIX.search(path) else blob_base) + url

    text = rewriteUrls(README_PATH.read_text(encoding="utf-8"), absolute)
    output_path.write_text(text, encoding="utf-8")
    print(f"Wrote {output_path} with links absolute to {repository}@{branch}.")
    return 0


def main(arguments: list[str]) -> int:
    """Dispatch the command line.

    Parameters:
        arguments: ``sys.argv[1:]``.

    Returns:
        The process exit code.
    """

    match arguments:
        case ["check"]:
            return check()
        case ["render", repository, branch, output]:
            return render(repository, branch, Path(output))
        case _:
            print(__doc__, file=sys.stderr)
            return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
