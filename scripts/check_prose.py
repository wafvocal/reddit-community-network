"""Flag vague, informal or inflated words in the project's prose.

Checks README.md, docs/*.md, the daily audits and the Markdown cells
of the report notebook (main.ipynb), skipping code blocks and inline
code. docs/archive and the v0 audit reports are
left out because they quote the v0 text. A line that ends with
``<!-- prose-ok -->`` is skipped, for a word used in a defined
technical sense. Exits 1 if anything is flagged.

Usage::

    python scripts/check_prose.py [paths ...]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Words and phrases that need a number, a test or a specific claim.
BANNED = [
    "robust",
    "robustly",
    "significant",
    "significantly",
    "various",
    "numerous",
    "a lot",
    "lots of",
    "huge",
    "massive",
    "very",
    "really",
    "basically",
    "pretty good",
    "stuff",
    "things",
    "interesting",
    "crucial",
    "pivotal",
    "leverage",
    "delve",
    "showcase",
    "underscore",
    "seamless",
    "comprehensive",
    "extensive",
    "cutting-edge",
    "state-of-the-art",
    "key",
    "novel",
]
PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in BANNED) + r")\b",
    re.IGNORECASE,
)
# Em dashes anywhere; en dashes except in number ranges (4\u20137).
DASHES = re.compile(r"\u2014|(?<!\d)\u2013|\u2013(?!\d)")
INLINE_CODE = re.compile(r"`[^`]*`")
# A bold or italic label ending in a period, used as a paragraph
# opener ("**Context.** ..."); the author asked for continuous prose.
# Figure, table and research-question numbers are the usual exception.
RUN_IN = re.compile(
    r"(^|\s)(\*\*|\*)(?!Figure |Table |RQ\d)[A-Z][^*]{0,40}\.\2(\s|$)"
)
SKIP = {"REPORT_RUBRIC.md"}


def rel(path: Path) -> str:
    """Return ``path`` relative to the repo root when possible."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def default_paths() -> list[Path]:
    """Return the markdown files checked by default."""
    docs = [
        p
        for p in (ROOT / "docs").rglob("*.md")
        if not {"archive", "audit"} & set(p.relative_to(ROOT).parts)
        and p.name not in SKIP
    ]
    daily = sorted((ROOT / "docs" / "audit" / "daily").glob("*.md"))
    return [ROOT / "README.md", *sorted(docs), *daily, ROOT / "main.ipynb"]


def read_lines(path: Path) -> list[str]:
    """Return the prose lines of a Markdown file or a notebook."""
    text = path.read_text(encoding="utf-8")
    if path.suffix != ".ipynb":
        return text.splitlines()
    cells = json.loads(text)["cells"]
    lines = []
    for cell in cells:
        if cell["cell_type"] == "markdown":
            source = cell["source"]
            if isinstance(source, list):
                source = "".join(source)
            lines.extend(source.splitlines())
    return lines


def check_file(path: Path) -> list[str]:
    """Return one message per flagged word or dash in ``path``."""
    problems = []
    in_code = False
    lines = read_lines(path)
    for number, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.rstrip().endswith("<!-- prose-ok -->"):
            continue
        text = INLINE_CODE.sub("", line)
        for match in PATTERN.finditer(text):
            problems.append(f"{rel(path)}:{number}: '{match.group(0)}'")
        if DASHES.search(text):
            problems.append(f"{rel(path)}:{number}: dash")
        if RUN_IN.search(text):
            problems.append(f"{rel(path)}:{number}: run-in label")
    return problems


def short_openers(path: Path) -> list[str]:
    """Return paragraphs whose first sentence is under eight words.

    The author asked for paragraphs that open with a full statement,
    not a clipped lead-in such as "Activity is concentrated:".
    """
    problems = []
    lines = read_lines(path)
    block: list[str] = []
    start = 0
    in_code = False
    for number, line in enumerate([*lines, ""], start=1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            block = []
            continue
        if in_code:
            continue
        if line.strip().lower() in ("## references", "# references"):
            break
        if line.strip():
            if not block:
                start = number
            block.append(line.strip())
            continue
        if block:
            text = INLINE_CODE.sub("x", " ".join(block))
            skip = text.startswith(
                ("#", "|", "!", "<", "-", "*", "[", "Date:", ">")
            ) or (text[:2].rstrip(".").isdigit())
            first = re.split(r"(?<=[.?!:;])\s+", text)[0]
            exempt = block[0].endswith("<!-- prose-ok -->")
            if not skip and not exempt and len(first.split()) < 8:
                problems.append(f"{rel(path)}:{start}: short opener")
        block = []
    return problems


def main(argv: list[str]) -> int:
    """Check the given files, or the defaults, and print problems."""
    paths = [Path(a) for a in argv] or default_paths()
    problems = [
        p
        for path in paths
        if path.exists()
        for p in [*check_file(path), *short_openers(path)]
    ]
    for problem in problems:
        print(problem)
    print(f"{len(problems)} flagged in {len(paths)} files")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
