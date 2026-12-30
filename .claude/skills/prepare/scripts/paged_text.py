"""Reading and writing the page-marked texts and reports that every job shares.

A page marker is a line of its own: === 12 ===, <p.12> or <12>.
"""

import re
import sys
from collections import Counter

MARKERS = [re.compile(p) for p in (r"\s*===\s*(\d+)\s*===\s*$", r"\s*<p\.(\d+)>\s*$", r"\s*<(\d+)>\s*$")]


def read_pages(path):
    """[(page number, marker line, [lines])], in file order.

    Anything before the first marker comes back as page None. Joining all the
    marker lines and lines with newlines gives the file back exactly.
    """
    lines = path.read_bytes().decode("utf-8").split("\n")
    marker = next((m for m in MARKERS if any(m.match(l) for l in lines)), None)
    if marker is None:
        sys.exit(f"{path}: no page markers (=== 12 ===, <p.12> or <12>)")
    pages = [(None, None, [])]
    for line in lines:
        m = marker.match(line)
        if m:
            pages.append((int(m[1]), line, []))
        else:
            pages[-1][2].append(line)
    numbers = Counter(n for n, _, _ in pages)
    twice = [n for n, count in numbers.items() if count > 1]
    if twice:
        sys.exit(f"{path}: page numbers used more than once: {twice}")
    return pages


def parse_page_list(spec):
    """'12-21,30' -> {12, ..., 21, 30}; '4-44/2' -> {4, 6, ..., 44}"""
    wanted = set()
    for part in spec.split(","):
        span, _, step = part.partition("/")
        first, _, last = span.partition("-")
        wanted.update(range(int(first), int(last or first) + 1, int(step or 1)))
    return wanted


def page_folder(job, number):
    return job / "pages" / f"{number:04d}"


def page_folders(job):
    """{page number: folder} for the pages that have a folder, in page order."""
    return {int(d.name): d for d in sorted((job / "pages").glob("[0-9]*"), key=lambda d: int(d.name))}


def write_report(path, columns, rows):
    """Tab-separated, one row per line; tabs and line breaks inside a value are written \\t and \\n."""
    clean = lambda value: str(value).replace("\t", "\\t").replace("\n", "\\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\t".join(columns) + "\n")
        for row in rows:
            f.write("\t".join(clean(row[c]) for c in columns) + "\n")
