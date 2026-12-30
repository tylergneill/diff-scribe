#!/usr/bin/env python3
"""Diff a base against a suggester, then apply the scribes' verdicts.

  reconcile.py diff JOB [--pages 12-21,30] [--workers 25]
  reconcile.py report JOB

JOB is a folder such as text_data/hjm/ holding base.txt and suggester.txt. Both
carry the same page markers, each on its own line: === 12 ===, <p.12> or <12>.

diff writes JOB/pages/0012/diffs.json for every page where the texts disagree and
says where the pair looks badly aligned. For the pages still to do it writes
JOB/workflow.js, with scribe.md and the job's notes.md built in word for word, and
prints the pages in groups, one JSON list per line, one workflow for each.
Scribes write verdicts.json beside each diffs.json.

report writes JOB/reconciled.txt, which is the base with every verdict applied, and
JOB/report.tsv, one row per disagreement.

The prompt (../scribe.md), the diffing (word_diffs, page_diffs) and the applying
(rebuild_line) are sane-diff's own, except that a line that only the suggester has is added
as a line of its own (added_lines). The prompt calls the base `etext`, the suggester `ocr`
and the scribe's own reading `other`, so the files that the scribes read and write do too.
The report uses this tool's names.
"""

import argparse
import difflib
import json
import math
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "prepare/scripts"))
from paged_text import page_folder, page_folders, parse_page_list, read_pages, write_report

SCRIBE = Path(__file__).parents[1] / "scribe.md"
SOURCES = {"etext": "base", "ocr": "suggester", "other": "scribe"}
COLUMNS = ("page", "line", "id", "base", "suggester", "reading", "source", "note")
FAR_APART = 0.5  # line pairs less alike than this are probably misaligned

WORKFLOW = """export const meta = {
  name: 'reconcile-pages',
  description: 'One scribe per page directory',
  phases: [{ title: 'Reconcile' }],
}
const PROMPT = %s
phase('Reconcile')
await parallel(args.map(dir => () =>
  agent(PROMPT + '\\n' + dir, { label: dir.split('/').pop(), phase: 'Reconcile', agentType: 'general-purpose' })))
"""


def load_text(path):
    """read_pages, without the empty line that the file's last newline leaves behind."""
    pages = read_pages(path)
    if pages[-1][2] and pages[-1][2][-1] == "":
        pages[-1][2].pop()
    return pages


# --------------------------------------------------------------------- diffing

def word_diffs(base_line, sugg_line):
    """Word-level disagreements within a pair of lines.

    Returns a list of (word_index, word_span, base_reading, sugg_reading)
    where word_index is the index into the base line's words (or the
    insertion point, for words the base lacks) and word_span is how many
    base words the item covers. Empty string means "absent here".

    A run whose two sides differ only in whitespace — `tvak cakṣuṣī` against
    `tvakcakṣuṣī` — is one question about the printed page, not one question
    per token, so it is emitted as a single item spanning both words rather
    than as a pair in which one half has no suggester reading at all.
    """
    bwords = base_line.split()
    swords = sugg_line.split()
    out = []
    matcher = difflib.SequenceMatcher(a=bwords, b=swords, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace":
            if "".join(bwords[i1:i2]) == "".join(swords[j1:j2]):
                # Same characters, different spacing: one item for the run.
                out.append((i1, i2 - i1, " ".join(bwords[i1:i2]),
                            " ".join(swords[j1:j2])))
                continue
            # Pair them up positionally; the leftovers are adds or drops.
            span = max(i2 - i1, j2 - j1)
            for k in range(span):
                e = bwords[i1 + k] if i1 + k < i2 else ""
                o = swords[j1 + k] if j1 + k < j2 else ""
                out.append((min(i1 + k, i2 - 1 if i2 > i1 else i1), 1, e, o))
        elif tag == "delete":
            for k in range(i1, i2):
                out.append((k, 1, bwords[k], ""))
        elif tag == "insert":
            for k in range(j1, j2):
                out.append((i1, 0, "", swords[k]))
    return out


def page_diffs(page_no, blines, slines):
    """All diff items for one page, line-aligned then word-aligned.

    Where the suggester has a line that the base lacks, the line's items also have an
    `extra`: how many base lines come before it, and its number in the suggester. That is
    for report only, and is not written to diffs.json.
    """
    items = []
    matcher = difflib.SequenceMatcher(a=blines, b=slines, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        span = max(i2 - i1, j2 - j1)
        for k in range(span):
            bline = blines[i1 + k] if i1 + k < i2 else ""
            sline = slines[j1 + k] if j1 + k < j2 else ""
            lineno = (i1 + k if i1 + k < i2 else i2 - 1 if i2 > i1 else i1) + 1
            if bline.strip() == sline.strip():
                continue
            extra = {} if i1 + k < i2 else {"extra": (i2, j1 + k)}
            for widx, wspan, bword, sword in word_diffs(bline, sline):
                items.append(
                    {
                        "id": f"p{page_no:04d}-{len(items) + 1:03d}",
                        "page": page_no,
                        "line": lineno,
                        "word_index": widx,
                        "word_span": wspan,
                        "etext": bword,  # the base
                        "ocr": sword,    # the suggester
                        "context": bline if bline else sline,
                        **extra,
                    }
                )
    return items


def report_alignment(base, sugg, items, whole):
    """Print what suggests that the two texts are not lined up, or need a clean-up first."""
    print("most frequent:", "; ".join(
        f"{b or '(nothing)'} : {s or '(nothing)'} x{c}"
        for (b, s), c in Counter((i["etext"], i["ocr"]) for i in items).most_common(5) if c > 1) or "none repeat")
    if whole and set(base) != set(sugg):
        print("pages only in the base:", sorted(set(base) - set(sugg)),
              "only in the suggester:", sorted(set(sugg) - set(base)))
    uneven = [f"{n}: {len(base[n])}, {len(sugg[n])}" for n in base if n in sugg and len(base[n]) != len(sugg[n])]
    if uneven:
        print("pages with a different number of lines (page: base, suggester):", ", ".join(uneven))
    for n, k in sorted({(i["page"], i["line"]) for i in items}):
        # either text may be the shorter one
        b, s = (lines[k - 1] if k <= len(lines) else "" for lines in (base[n], sugg[n]))
        if difflib.SequenceMatcher(None, "".join(b.split()), "".join(s.split()), autojunk=False).ratio() < FAR_APART:
            print(f"lines far apart, p. {n} line {k}: {b}  |  {s}")


def write_workflow(job, pages, workers):
    """JOB/workflow.js for the scribes, and the pages in as many groups as it takes.

    One workflow runs at most min(16, CPUs - 2) agents at a time, so several are
    started together to reach `workers` agents in flight.
    """
    prompt = SCRIBE.read_text(encoding="utf-8")
    if (job / "notes.md").exists():
        prompt = (prompt.rstrip() + "\n\n## Editor's notes\n\n"
                  + (job / "notes.md").read_text(encoding="utf-8").strip() + "\n")
    script = job / "workflow.js"
    script.write_text(WORKFLOW % json.dumps(prompt, ensure_ascii=False), encoding="utf-8")
    dirs = [str(page_folder(job, n).resolve()) for n in pages]
    per_workflow = max(1, min(16, (os.cpu_count() or 4) - 2))
    groups = min(len(dirs), math.ceil(workers / per_workflow))
    print(f"script: {script.resolve()}")
    print(f"{len(dirs)} pages to do, in {groups} workflows:")
    for i in range(groups):
        print(json.dumps(dirs[i::groups]))


def diff(job, only, workers):
    base = {n: l for n, _, l in load_text(job / "base.txt") if n is not None}
    sugg = {n: l for n, _, l in load_text(job / "suggester.txt") if n is not None}
    shared = sorted(n for n in base if n in sugg and (only is None or n in only))
    new = {n: [{k: v for k, v in i.items() if k != "extra"} for i in page_diffs(n, base[n], sugg[n])]
           for n in shared}
    text = {n: json.dumps({"page": n, "items": items}, ensure_ascii=False, indent=2) + "\n"
            for n, items in new.items()}

    # Verdicts describe the diffs they were made from, so never change those under them.
    done = {n for n in shared if (page_folder(job, n) / "verdicts.json").exists()}
    stale = [n for n in done
             if not new[n] or (page_folder(job, n) / "diffs.json").read_text(encoding="utf-8") != text[n]]
    if stale:
        sys.exit(f"The diffs would change on pages that already have verdicts: {sorted(stale)}\n"
                 f"Delete verdicts.json there to redo them, or put the old texts back.")
    for n in shared:
        if new[n]:
            page_folder(job, n).mkdir(parents=True, exist_ok=True)
            (page_folder(job, n) / "diffs.json").write_text(text[n], encoding="utf-8")
        else:
            (page_folder(job, n) / "diffs.json").unlink(missing_ok=True)

    items = [i for n in shared for i in new[n]]
    print(f"{len(items)} disagreements on {sum(map(bool, new.values()))} of {len(shared)} pages")
    report_alignment(base, sugg, items, only is None)
    todo = [n for n in shared if new[n] and n not in done]
    if todo:
        write_workflow(job, todo, workers)
    else:
        print("every page has verdicts")


# ------------------------------------------------------- applying and reporting

def rebuild_line(line, items):
    """Apply this line's verdicts to one base line.

    Works on the word list rather than by string substitution, so a word that
    appears twice on a line is not changed in the wrong place. Items are keyed
    by word_index; several may share an index when the suggester merged tokens, in which
    case they are applied in id order and empty readings drop the word.

    An item's word_span says how many base words it replaces: a spacing
    item covering `tvak cakṣuṣī` has span 2, so the second word is consumed
    by the item rather than emitted again on its own. A span of 0 is an
    insertion before the word at word_index (a word only the suggester has);
    it replaces nothing, so that base word is still emitted after it.
    """
    words = line.split()
    # Group by index: a merge puts the joined token at one index and leaves
    # its partner resolving to empty at another.
    by_index = {}
    for it in sorted(items, key=lambda i: i["id"]):
        by_index.setdefault(it["word_index"], []).append(it)

    def emit(hit):
        reading = hit["reading"]
        if reading == "":
            return  # the word is absorbed into a neighbouring token
        out.append(reading)

    out = []
    absorbed = 0
    for idx, word in enumerate(words):
        hits = by_index.pop(idx, None)
        if not hits:
            if absorbed > 0:
                absorbed -= 1  # consumed by a preceding multi-word item
                continue
            out.append(word)
            continue
        inserts = [h for h in hits if h.get("word_span", 1) == 0]
        replaces = [h for h in hits if h.get("word_span", 1) != 0]
        for hit in inserts:
            emit(hit)
        if not replaces:
            if absorbed > 0:
                absorbed -= 1
                continue
            out.append(word)
            continue
        absorbed = max(h.get("word_span", 1) for h in replaces) - 1
        for hit in replaces:
            emit(hit)

    # Insertions past the end of the base line (the suggester had a word the base lacks).
    for idx in sorted(by_index):
        for hit in by_index[idx]:
            emit(hit)

    rebuilt = " ".join(out)
    # Preserve the original leading indentation.
    indent = line[:len(line) - len(line.lstrip())]
    return indent + rebuilt if rebuilt else line


def added_lines(items):
    """The lines to add to a page, {how many base lines come before them: [line, ...]}.

    Each is made of the readings that were accepted for one line that only the suggester
    has. If none were, there is no line to add.
    """
    by_line = {}
    for item in sorted(items, key=lambda i: i["id"]):
        by_line.setdefault(item["extra"], []).append(item)
    added = {}
    for (before, _), words in sorted(by_line.items()):
        reading = " ".join(w["reading"] for w in words if w["reading"])
        if reading:
            line = words[0]["context"]
            added.setdefault(before, []).append(line[:len(line) - len(line.lstrip())] + reading)
    return added


def load_verdicts(folder, problems):
    """This page's items, each with the `reading` to put in, its `source` and `note`.

    An item without a usable verdict keeps the base reading, and is a problem.
    """
    def problem(text):
        problems.append(f"p. {int(folder.name)}: {text}")

    items = json.loads((folder / "diffs.json").read_text(encoding="utf-8"))["items"]
    verdicts = {}
    try:
        for v in json.loads((folder / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]:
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
        item.update(reading=item["etext"], source="", note="")
        if verdicts is None:
            continue
        v = verdicts.pop(item["id"], None)
        if v is None or v.get("choice") not in SOURCES or (v["choice"] == "other" and v.get("reading") is None):
            problem(f"no usable verdict for {item['id']}, left as in the base")
            continue
        reading = v.get("reading")
        item.update(reading=item[v["choice"]] if reading is None else reading,
                    source=SOURCES[v["choice"]], note=v.get("note") or "")
    if verdicts:
        problem(f"verdicts for items that do not exist: {sorted(verdicts)}")
    return items


def report(job):
    problems, by_page = [], {}
    for n, folder in page_folders(job).items():
        if (folder / "diffs.json").exists():
            by_page[n] = load_verdicts(folder, problems)

    sugg = {n: l for n, _, l in load_text(job / "suggester.txt") if n is not None}
    out, rows = [], []
    for n, marker, lines in load_text(job / "base.txt"):
        if marker is not None:
            out.append(marker)
        items = by_page.get(n, [])
        rows += [{**i, "base": i["etext"], "suggester": i["ocr"]} for i in items]
        extra = {i["id"]: i["extra"] for i in page_diffs(n, lines, sugg[n]) if "extra" in i} if items else {}
        added = added_lines([{**i, "extra": extra[i["id"]]} for i in items if i["id"] in extra])
        out += added.get(0, [])
        for number, line in enumerate(lines, 1):
            here = [i for i in items if i["line"] == number and i["id"] not in extra]
            out.append(rebuild_line(line, here) if here else line)
            out += added.get(number, [])
    (job / "reconciled.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    write_report(job / "report.tsv", COLUMNS, rows)

    counts = Counter(r["source"] or "undecided" for r in rows)
    print(f"{len(rows)} disagreements: "
          + ", ".join(f"{s} {counts[s]}" for s in (*SOURCES.values(), "undecided") if counts[s]))
    print(f"wrote {job / 'reconciled.txt'} and {job / 'report.tsv'}")
    for p in problems:
        print("PROBLEM", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["diff", "report"])
    ap.add_argument("job", type=Path)
    ap.add_argument("--pages", type=parse_page_list, help="diff: only these pages, e.g. 12-21,30")
    ap.add_argument("--workers", type=int, default=25, help="diff: scribes at work at the same time")
    args = ap.parse_args()
    if args.action == "diff":
        diff(args.job, args.pages, args.workers)
    else:
        report(args.job)


if __name__ == "__main__":
    main()
