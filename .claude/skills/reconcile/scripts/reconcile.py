#!/usr/bin/env python3
"""Diff a base against a suggester, then apply the scribes' decisions.

  reconcile.py diff JOB [--pages 12-21,30]
  reconcile.py report JOB

JOB is a folder such as work/hjm/ holding base.txt and suggester.txt. Both
carry the same page markers, each on its own line: === 12 ===, <p.12> or <12>.

diff writes JOB/pages/0012/diffs.json for every page where the texts disagree,
says where the pair looks badly aligned, and prints the pages still to do.
Scribes then write verdicts.json beside each diffs.json (see ../scribe.md).

report writes JOB/corrected.txt, which is the base with every decision applied
and nothing else touched, and JOB/report.tsv, one row per disagreement.
"""

import argparse
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

MARKERS = [re.compile(p) for p in (r"\s*===\s*(\d+)\s*===\s*$", r"\s*<p\.(\d+)>\s*$", r"\s*<(\d+)>\s*$")]
SOURCES = ("base", "suggester", "scribe")
COLUMNS = ("page", "line", "id", "base", "suggester", "reading", "source", "note")
FAR_APART = 0.5  # line pairs less alike than this are probably misaligned


# ---------------------------------------------------------------- reading texts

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
    """'12-21,30' -> {12, ..., 21, 30}"""
    wanted = set()
    for part in spec.split(","):
        first, _, last = part.partition("-")
        wanted.update(range(int(first), int(last or first) + 1))
    return wanted


# --------------------------------------------------------------------- diffing

def likeness(a, b):
    """0 to 1, ignoring spaces."""
    return difflib.SequenceMatcher(None, "".join(a.split()), "".join(b.split()), autojunk=False).ratio()


def pair_lines(base, sugg):
    """Pair up two runs of differing lines: [(base index or None, suggester index or None)].

    Lines are paired by likeness, so a line that only one text has is found as
    such instead of shifting every pair after it. Leaving two lines unpaired
    costs more than any pair, so None appears only where the counts differ.
    """
    gap = 0.6
    cost = [[(gap * (i + j), None) for j in range(len(sugg) + 1)] for i in range(len(base) + 1)]
    for i in range(len(base) + 1):
        for j in range(len(sugg) + 1):
            ways = []
            if i and j:
                ways.append((cost[i-1][j-1][0] + 1 - likeness(base[i-1], sugg[j-1]), "pair"))
            if i:
                ways.append((cost[i-1][j][0] + gap, "base only"))
            if j:
                ways.append((cost[i][j-1][0] + gap, "suggester only"))
            if ways:
                cost[i][j] = min(ways)
    pairs, i, j = [], len(base), len(sugg)
    while i or j:
        way = cost[i][j][1]
        i, j = i - (way != "suggester only"), j - (way != "base only")
        pairs.append((None if way == "suggester only" else i, None if way == "base only" else j))
    return pairs[::-1]


def diff_words(base_line, sugg_line):
    """[(index of the first base word, number of base words, suggester reading)]"""
    b, s = base_line.split(), sugg_line.split()
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, b, s, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if i2 - i1 == j2 - j1:  # word for word
            out += [(i1 + k, 1, s[j1 + k]) for k in range(i2 - i1)]
        else:                   # split, joined, added or left out: one question
            out.append((i1, i2 - i1, " ".join(s[j1:j2])))
    return out


def diff_page(number, base_lines, sugg_lines):
    """All disagreements on a page, and its badly matching line pairs.

    Blank lines and the amount of white space between words are not compared.
    An item's `at` is [first word, number of words] in its base line; an item
    with `at` null is a whole line to be added after base line `line`.
    """
    b = [(n, l) for n, l in enumerate(base_lines, 1) if l.strip()]
    s = [l for l in sugg_lines if l.strip()]
    items, far = [], []

    def add(line, at, base, suggester, context):
        items.append({"id": f"p{number:04d}-{len(items) + 1:03d}", "line": line, "at": at,
                      "base": base, "suggester": suggester, "context": context})

    keys = [" ".join(l.split()) for _, l in b], [" ".join(l.split()) for l in s]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, *keys, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        last = b[i1 - 1][0] if i1 else 0  # the base line that an added line comes after
        for i, j in pair_lines([l for _, l in b[i1:i2]], s[j1:j2]):
            if i is None:
                add(last, None, "", keys[1][j1 + j], "a whole line that only the suggester has")
                continue
            last, words = b[i1 + i][0], b[i1 + i][1].split()
            if j is None:
                add(last, [0, len(words)], " ".join(words), "", "a whole line that only the base has")
                continue
            if likeness(b[i1 + i][1], s[j1 + j]) < FAR_APART:
                far.append((last, " ".join(words), keys[1][j1 + j]))
            for first, count, reading in diff_words(b[i1 + i][1], s[j1 + j]):
                spot = " ".join(words[first:first + count])
                context = " ".join(words[:first] + [f"⟦{spot}⟧"] + words[first + count:])
                add(last, [first, count], spot, reading, context)
    return items, far


def diff(job, only):
    base = {n: l for n, _, l in read_pages(job / "base.txt") if n is not None}
    sugg = {n: l for n, _, l in read_pages(job / "suggester.txt") if n is not None}
    shared = [n for n in base if n in sugg and (only is None or n in only)]
    new, far, uneven = {}, [], []
    for n in shared:
        new[n], apart = diff_page(n, base[n], sugg[n])
        far += [(n, *f) for f in apart]
        counts = [sum(bool(l.strip()) for l in text[n]) for text in (base, sugg)]
        if counts[0] != counts[1]:
            uneven.append((n, *counts))

    # Decisions describe the diffs they were made from, so never change those under them.
    folder = lambda n: job / "pages" / f"{n:04d}"
    text = {n: json.dumps({"page": n, "items": items}, ensure_ascii=False, indent=1) + "\n"
            for n, items in new.items()}
    stale = [n for n in shared if (folder(n) / "verdicts.json").exists()
             and (not new[n] or (folder(n) / "diffs.json").read_text(encoding="utf-8") != text[n])]
    if stale:
        sys.exit(f"The texts changed on pages that already have verdicts: {stale}\n"
                 f"Delete verdicts.json there to redo them, or put the old texts back.")
    for n in shared:
        if new[n]:
            folder(n).mkdir(parents=True, exist_ok=True)
            (folder(n) / "diffs.json").write_text(text[n], encoding="utf-8")
        else:
            (folder(n) / "diffs.json").unlink(missing_ok=True)

    items = [i for n in shared for i in new[n]]
    bare = lambda s: "".join(s.split())
    spacing = sum(i["at"] is not None and bare(i["base"]) == bare(i["suggester"]) for i in items)
    print(f"{len(items)} disagreements on {sum(map(bool, new.values()))} of {len(shared)} pages "
          f"({spacing} are only spacing)")
    common = Counter((i["base"], i["suggester"]) for i in items).most_common(5)
    print("most frequent:", "; ".join(f"{b or '(nothing)'} : {s or '(nothing)'} x{c}" for (b, s), c in common if c > 1)
          or "none repeat")
    if only is None and set(base) != set(sugg):
        print("pages only in the base:", sorted(set(base) - set(sugg)),
              "only in the suggester:", sorted(set(sugg) - set(base)))
    if uneven:
        print("pages with a different number of lines (page: base, suggester):",
              ", ".join(f"{n}: {x}, {y}" for n, x, y in uneven))
    for n, line, x, y in far:
        print(f"lines far apart, p. {n} line {line}: {x}  |  {y}")
    todo = [n for n in shared if new[n] and not (folder(n) / "verdicts.json").exists()]
    print(f"to do: {len(todo)} pages")
    for n in todo:
        print(f"{folder(n).resolve()}  {len(new[n])} items")


# ------------------------------------------------------- applying and reporting

def load_decisions(page_dir, problems):
    """This page's items, each with `reading`, `source` and `note` filled in.

    An item without a usable verdict keeps the base reading, and is a problem.
    """
    def problem(text):
        problems.append(f"p. {int(page_dir.name)}: {text}")

    items = json.loads((page_dir / "diffs.json").read_text(encoding="utf-8"))["items"]
    verdicts = {}
    try:
        for v in json.loads((page_dir / "verdicts.json").read_text(encoding="utf-8")):
            if v["id"] in verdicts:
                problem(f"two verdicts for {v['id']}, the second one used")
            verdicts[v["id"]] = v
    except FileNotFoundError:
        problem(f"not done yet, {len(items)} items left as in the base")
        verdicts = None
    except (ValueError, TypeError, KeyError) as error:
        problem(f"verdicts.json is not readable ({error!r}), {len(items)} items left as in the base")
        verdicts = None
    for item in items:
        item.update(reading=item["base"], source="", note="")
        if verdicts is None:
            continue
        v = verdicts.pop(item["id"], None)
        if v is None:
            problem(f"no verdict for {item['id']}, left as in the base")
            continue
        source, reading = v.get("source"), " ".join(str(v.get("reading") or "").split())
        if source not in SOURCES or (source == "scribe" and "reading" not in v):
            problem(f"unusable verdict for {item['id']}, left as in the base: {v}")
            continue
        if source == "scribe":  # a scribe's own reading may turn out to be one of the two
            source = next((s for s in ("base", "suggester") if item[s] == reading), "scribe")
        item.update(reading=reading if source == "scribe" else item[source],
                    source=source, note=" ".join(str(v.get("note") or "").split()))
    if verdicts:
        problem(f"verdicts for items that do not exist: {sorted(verdicts)}")
    return items


def apply_items(line, items):
    """One base line with its readings put in; all other characters stay as they are."""
    words = [m.span() for m in re.finditer(r"\S+", line)]
    for item in sorted(items, key=lambda i: i["at"], reverse=True):  # right to left, so places stay valid
        first, count = item["at"]
        reading = item["reading"]
        if reading == item["base"]:
            continue
        if count:
            start, end = words[first][0], words[first + count - 1][1]
            if not reading:  # take one neighbouring space out with the word
                if end < len(line):
                    end += 1
                elif start:
                    start -= 1
        elif first < len(words):
            start = end = words[first][0]
            reading += " "
        else:
            start = end = words[-1][1]
            reading = " " + reading
        line = line[:start] + reading + line[end:]
    return line


def report(job):
    problems, rows, by_page = [], [], {}
    for page_dir in sorted((job / "pages").glob("[0-9]*"), key=lambda d: int(d.name)):
        if (page_dir / "diffs.json").exists():
            by_page[int(page_dir.name)] = load_decisions(page_dir, problems)

    out = []
    for n, marker, lines in read_pages(job / "base.txt"):
        if marker is not None:
            out.append(marker)
        items = by_page.get(n, [])
        rows += [{**i, "page": n} for i in items]
        for number, line in enumerate([None] + lines):
            here = [i for i in items if i["line"] == number]
            if line is not None:
                new = apply_items(line, [i for i in here if i["at"] is not None])
                if new.strip() or not line.strip():  # a line whose every word went is dropped
                    out.append(new)
            out += [i["reading"] for i in here if i["at"] is None and i["reading"]]
    (job / "corrected.txt").write_bytes("\n".join(out).encode("utf-8"))

    with open(job / "report.tsv", "w", encoding="utf-8") as f:
        for row in [dict(zip(COLUMNS, COLUMNS))] + rows:
            f.write("\t".join(str(row[c]) for c in COLUMNS) + "\n")

    counts = Counter(r["source"] or "undecided" for r in rows)
    print(f"{len(rows)} disagreements: " + ", ".join(f"{s} {counts[s]}" for s in (*SOURCES, "undecided") if counts[s]))
    print(f"wrote {job / 'corrected.txt'} and {job / 'report.tsv'}")
    for p in problems:
        print("PROBLEM", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["diff", "report"])
    ap.add_argument("job", type=Path)
    ap.add_argument("--pages", type=parse_page_list, help="diff: only these pages, e.g. 12-21,30")
    args = ap.parse_args()
    if args.action == "diff":
        diff(args.job, args.pages)
    else:
        report(args.job)


if __name__ == "__main__":
    main()
