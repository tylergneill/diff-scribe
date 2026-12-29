#!/usr/bin/env python3
"""List the pages still to transcribe, then join the transcriptions into one text.

  transcribe.py pages JOB [--pages 12-21,30]
  transcribe.py report JOB

JOB is a folder such as text_data/hjm/ with page images in JOB/pages/0012/page.jpg.
Scribes write transcription.txt beside each image (see ../scribe.md).

report writes JOB/transcription.txt, all pages in order under markers of the form
=== 12 ===, and JOB/report.tsv, the scribes' doubts and notes with the page and line
they belong to. It also points out marks and characters that break the rules.
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "prepare/scripts"))
from paged_text import page_folders, parse_page_list, write_report

COLUMNS = ("page", "line", "kind", "note", "text")
MARK = re.compile(r"""
    \?
  | \d+(?:[.,–-]\d+)*[a-z]*                  # margin number: {5} {1.20} {4–75}
  | (?:illegible|lost)\ ~\d+
  | hole | ornament | siddham                # these and the next only in manuscripts
  | del:\ .+ | ins:\ .+ | corr:\ .+→.+
""", re.X)
SECTION = re.compile(r"--- (footnotes|apparatus|margin) ---")
DEVANAGARI, LATIN = re.compile(r"[ऀ-ॣ०-ॿ]"), re.compile(r"[^\W\d_ऀ-ॿ]")


def read_transcription(path, page):
    """(text lines, report rows, problems) of one page.

    Notes (%% lines) and {?} marks leave the text and become report rows; every other
    mark stays, since it says something about the source.
    """
    raw = path.read_text(encoding="utf-8")
    text = unicodedata.normalize("NFC", raw).strip("\n").split("\n")
    lines, rows, problems, doubts, doubtful = [], [], [], 0, []
    head = re.fullmatch(r"=== (\d+) ===", text[0].strip())  # Clay scribes write one
    if head:
        text = text[1:]
        if int(head[1]) != page:
            problems.append(f"p. {page}: the scribe's file says page {head[1]}")
    for line in map(str.rstrip, text):
        note = re.match(r"%%\s*([^:]+):\s*(.*)", line)
        if line.startswith("%%"):
            kind, words = note.groups() if note else ("note", line[2:].strip())
            # A note stands under its line; at the top of a page it has none.
            rows.append({"page": page, "line": len(lines) or "", "kind": kind, "note": words,
                         "text": lines[-1].strip() if lines else ""})
            continue
        at = f"p. {page} line {len(lines) + 1}"
        bare = line.replace("\\{", "").replace("\\}", "")
        marks = re.findall(r"\{([^{}]*)\}", bare)
        doubts += marks.count("?")
        if "?" in marks:
            doubtful.append((len(lines) + 1, line))
        problems += [f"{at}: unknown mark {{{m}}}" for m in marks if not MARK.fullmatch(m)]
        if re.search(r"[{}]", re.sub(r"\{[^{}]*\}", "", bare)):
            problems.append(f"{at}: unbalanced braces")
        if line.startswith("---") and not SECTION.fullmatch(line):
            problems.append(f"{at}: unknown section {line}")
        if re.search(r"[ऀ-ॿ]:", bare):
            problems.append(f"{at}: a colon after a Devanagari letter, probably a visarga")
        lines.append(line.replace("{?}", ""))
    # Clay scribes put their notes at the foot of the page: find the line meant.
    for row in rows:
        word = re.split(r"\s+—\s", row["note"])[0].strip().replace("{?}", "")
        if row["kind"].strip().lower() == "uncertain":
            for number, line in doubtful:
                if word and word + "{?}" in line:
                    row["line"], row["text"] = number, line.replace("{?}", "").strip()
                    break
    explained = sum(r["kind"].strip().lower() == "uncertain" for r in rows)
    if doubts != explained:
        problems.append(f"p. {page}: {doubts} {{?}} marks but {explained} 'uncertain' notes")
    return lines, rows, problems


def stray_letters(pages):
    """Lines with a few letters of a script that the text as a whole is not in."""
    def letters(line):
        plain = "" if SECTION.fullmatch(line) else re.sub(r"\{[^{}]*\}", "", line)
        return DEVANAGARI.findall(plain), LATIN.findall(plain)

    totals = [sum(len(letters(l)[k]) for lines in pages.values() for l in lines) for k in (0, 1)]
    minor = 0 if totals[0] < totals[1] else 1
    if totals[minor] > 0.05 * sum(totals):  # a text in two scripts
        return []
    return [f"p. {n} line {k}: {('Devanagari', 'Latin')[minor]} letters {''.join(letters(l)[minor])}"
            for n, lines in pages.items() for k, l in enumerate(lines, 1) if letters(l)[minor]]


def list_pages(job, only):
    folders = {n: f for n, f in page_folders(job).items() if only is None or n in only}
    todo = [f for f in folders.values() if (f / "page.jpg").exists() and not (f / "transcription.txt").exists()]
    print(f"to do: {len(todo)} of {len(folders)} pages")
    for folder in todo:
        print(folder.resolve())


def report(job):
    pages, rows, problems, missing = {}, [], [], []
    for n, folder in page_folders(job).items():
        if (folder / "transcription.txt").exists():
            pages[n], notes, wrong = read_transcription(folder / "transcription.txt", n)
            rows += notes
            problems += wrong
        else:
            missing.append(n)
    problems += stray_letters(pages)
    if missing:
        problems.append(f"no transcription for pages {missing}")
    text = "\n".join(f"=== {n} ===\n" + "".join(l + "\n" for l in lines) for n, lines in pages.items())
    (job / "transcription.txt").write_text(text, encoding="utf-8")
    write_report(job / "report.tsv", COLUMNS, rows)

    kinds = Counter(r["kind"] for r in rows)
    print(f"{len(pages)} pages. Notes: " + (", ".join(f"{k} {c}" for k, c in kinds.most_common()) or "none"))
    print(f"wrote {job / 'transcription.txt'} and {job / 'report.tsv'}")
    for p in problems:
        print("PROBLEM", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["pages", "report"])
    ap.add_argument("job", type=Path)
    ap.add_argument("--pages", type=parse_page_list, help="pages: only these, e.g. 12-21,30")
    args = ap.parse_args()
    if args.action == "pages":
        list_pages(args.job, args.pages)
    else:
        report(args.job)


if __name__ == "__main__":
    main()
