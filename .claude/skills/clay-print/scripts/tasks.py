#!/usr/bin/env python3
"""Write the task files for transcribing a Clay Sanskrit Library volume.

  tasks.py JOB --title "TITLE" [--pages 4-44/2] [--example FILE] [--batch 3]

Fills in ../task.md for every batch of pages that have an image and no
transcription.txt yet, writes one file per batch into JOB/tasks/, and prints their
paths. Each goes to one scribe. JOB/notes.md, if there is one, is added at the end.

--example is one finished page, for the scribes to see what is wanted.
"""

import argparse
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL.parent / "prepare/scripts"))
from paged_text import page_folders, parse_page_list


def image(folder):
    """The page's image: a PNG if there is one, since a JPEG loses a little."""
    return next((folder / n for n in ("page.png", "page.jpg") if (folder / n).exists()), None)


def image_lines(number, folder):
    lines = [f"   page {number}: {image(folder)}"]
    top, bottom = (folder / f"page_{half}.png" for half in "ab")
    if top.exists() and bottom.exists():
        lines.append(f"   higher-detail halves: {top} (top), {bottom.name} (bottom)")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--title", required=True)
    ap.add_argument("--pages", type=parse_page_list, help="default: every page with an image")
    ap.add_argument("--example", type=Path)
    ap.add_argument("--batch", type=int, default=3, help="pages per scribe")
    args = ap.parse_args()
    if args.example and not args.example.exists():
        sys.exit(f"no such example: {args.example}")

    job = args.job.resolve()
    todo = [(n, f) for n, f in page_folders(job).items()
            if (args.pages is None or n in args.pages) and image(f) and not (f / "transcription.txt").exists()]
    notes = job / "notes.md"
    fixed = {
        "title": args.title,
        "conventions": SKILL / "conventions.md",
        "example": "For a sense of the expected output you may read ONE finished example:\n"
                   f"   {args.example.resolve()} (do not read others)." if args.example
                   else "There is no finished example yet.",
        "notes": "\n\n" + notes.read_text(encoding="utf-8").strip() if notes.exists() else "",
    }
    template = (SKILL / "task.md").read_text(encoding="utf-8")
    (job / "tasks").mkdir(exist_ok=True)
    for i in range(0, len(todo), args.batch):
        batch = todo[i:i + args.batch]
        values = fixed | {
            "images": "\n".join(image_lines(n, f) for n, f in batch),
            "outputs": "\n".join(f"   page {n}: {f / 'transcription.txt'}" for n, f in batch),
            "page_list": ", ".join(str(n) for n, _ in batch),
        }
        text = template
        for key, value in values.items():
            text = text.replace("{" + key + "}", str(value))
        task = job / "tasks" / f"p{batch[0][0]:03d}-p{batch[-1][0]:03d}.md"
        task.write_text(text, encoding="utf-8")
        print(task)


if __name__ == "__main__":
    main()
