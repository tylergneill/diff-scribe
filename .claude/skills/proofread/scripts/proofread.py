#!/usr/bin/env python3
"""Lay out a base text page by page for proofreading, then apply the corrections.

  proofread.py pages JOB [--pages 12-21,30]
  proofread.py report JOB

JOB is a folder such as text_data/hjm/ holding base.txt, whose page markers stand on
lines of their own: === 12 ===, <p.12> or <12>.

pages writes JOB/pages/0012/text.txt, the page's lines with their numbers, and
prints the pages still to do. Scribes then write checks.json beside it (see
../scribe.md).

report writes JOB/proofread.txt, which is the base with the corrections made and
nothing else touched, and JOB/report.tsv, one row for every spot that was checked.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "prepare/scripts"))
from paged_text import page_folder, page_folders, parse_page_list, read_pages, write_report

RESULTS = ("corrected", "kept", "misprint", "unclear")
COLUMNS = ("page", "line", "base", "reading", "result", "why", "note")
NEIGHBOURS = 3  # lines shown from the page before and after, for sentences that run over


def lay_out(job, only):
    pages = [p for p in read_pages(job / "base.txt") if p[0] is not None]
    todo = []
    for i, (n, _, lines) in enumerate(pages):
        if only is not None and n not in only:
            continue
        filled = lambda k: [l for l in pages[k][2] if l.strip()] if 0 <= k < len(pages) else []
        text = "\n".join(
            [f"before: {l}" for l in filled(i - 1)[-NEIGHBOURS:]]
            + [f"{k}: {l}" for k, l in enumerate(lines, 1) if l.strip()]
            + [f"after: {l}" for l in filled(i + 1)[:NEIGHBOURS]]) + "\n"
        folder = page_folder(job, n)
        folder.mkdir(parents=True, exist_ok=True)
        if (folder / "checks.json").exists():
            # The checks point into this text, so never change it under them.
            if (folder / "text.txt").read_text(encoding="utf-8") != text:
                sys.exit(f"The base changed around page {n}, which is already proofread.\n"
                         f"Delete its checks.json to redo it, or put the old text back.")
            continue
        (folder / "text.txt").write_text(text, encoding="utf-8")
        todo.append(folder)
    print(f"to do: {len(todo)} pages")
    for folder in todo:
        print(folder.resolve(), "" if (folder / "page.jpg").exists() else " NO IMAGE")


def apply_check(lines, check):
    """Make one correction in the page's lines. Returns what is wrong with it, or None."""
    number, base, reading = check["line"], check["base"], check["reading"]
    if not isinstance(number, int) or not 1 <= number <= len(lines):
        return f"no line {number}"
    found = lines[number - 1].count(base) if base else 0
    if found != 1:
        return f"line {number} has {base!r} {found} times, not once"
    lines[number - 1] = lines[number - 1].replace(base, reading)
    return None


def report(job):
    problems, rows, out = [], [], []
    folders = page_folders(job)
    for n, marker, lines in read_pages(job / "base.txt"):
        if marker is not None:
            out.append(marker)
        folder = folders.get(n)
        if folder and (folder / "text.txt").exists():
            try:
                checks = json.loads((folder / "checks.json").read_text(encoding="utf-8"))
                checks = [{**dict.fromkeys(COLUMNS, ""), **c, "page": n} for c in checks]
            except FileNotFoundError:
                problems.append(f"p. {n}: not done yet")
                checks = []
            except (ValueError, TypeError) as error:
                problems.append(f"p. {n}: checks.json is not readable ({error!r}), nothing corrected")
                checks = []
            original = list(lines)
            for c in checks:
                wrong = None if c["result"] in RESULTS else f"unknown result {c['result']!r}"
                if c["result"] == "corrected":
                    # Look the words up in the untouched line too, so that one
                    # correction can never land inside another.
                    wrong = apply_check(list(original), c) or apply_check(lines, c)
                if wrong:
                    problems.append(f"p. {n}: not applied, {wrong}")
                    c["result"] = "not applied"
            rows += checks
        out += lines
    (job / "proofread.txt").write_bytes("\n".join(out).encode("utf-8"))
    write_report(job / "report.tsv", COLUMNS, rows)

    counts = Counter(r["result"] for r in rows)
    print(f"{len(rows)} spots checked: " + ", ".join(f"{r} {c}" for r, c in counts.most_common()))
    print(f"wrote {job / 'proofread.txt'} and {job / 'report.tsv'}")
    for p in problems:
        print("PROBLEM", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["pages", "report"])
    ap.add_argument("job", type=Path)
    ap.add_argument("--pages", type=parse_page_list, help="pages: only these, e.g. 12-21,30")
    args = ap.parse_args()
    if args.action == "pages":
        lay_out(args.job, args.pages)
    else:
        report(args.job)


if __name__ == "__main__":
    main()
