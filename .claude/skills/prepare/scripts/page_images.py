#!/usr/bin/env python3
"""Put page images from a PDF into a job's page folders, or remove them.

  page_images.py JOB [--pages 12-21,30] [--offset -151]
  page_images.py JOB --clean

Writes JOB/pages/0012/page.jpg from JOB/image.pdf, 0012 being the number that
the texts' page markers use. --offset is the PDF's page number minus that
number: -151 when the PDF's first page is printed page 152.

A scan is copied out of the PDF as it is stored; any other page is rendered at
300 DPI. --clean deletes the images and the scribes' scratch folders.

Needs poppler (brew install poppler).
"""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

DPI = 300


def run(*command):
    return subprocess.run([str(c) for c in command], capture_output=True, text=True, check=True).stdout


def extract(pdf, page, folder):
    """Write one PDF page to folder/page.jpg; True if it was copied, False if rendered."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "page.jpg").unlink(missing_ok=True)
    span = "-f", page, "-l", page
    run("pdfimages", "-j", *span, pdf, folder / "part")
    parts = sorted(folder.glob("part-*"))
    # one stored JPEG and no text layer drawn as type: the page is a plain scan
    scan = len(parts) == 1 and parts[0].suffix == ".jpg" and not run("pdffonts", *span, pdf).splitlines()[2:]
    if scan:
        parts[0].rename(folder / "page.jpg")
    else:
        run("pdftoppm", "-jpeg", "-r", DPI, *span, "-singlefile", pdf, folder / "page")
    for part in folder.glob("part-*"):
        part.unlink()
    return scan


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--pages", help="default: every page of the PDF")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--clean", action="store_true")
    args = ap.parse_args()

    if args.clean:
        for image in args.job.glob("pages/*/page.jpg"):
            image.unlink()
        for scratch in args.job.glob("pages/*/scratch"):
            shutil.rmtree(scratch)
        return

    pdf = args.job / "image.pdf"
    last = int(re.search(r"^Pages:\s+(\d+)", run("pdfinfo", pdf), re.M)[1])
    inside = range(max(1, 1 - args.offset), last - args.offset + 1)
    wanted = list(inside)
    if args.pages:
        wanted = []
        for part in args.pages.split(","):
            first, _, end = part.partition("-")
            wanted += range(int(first), int(end or first) + 1)
    outside = [n for n in wanted if n not in inside]
    copied = [extract(pdf, n + args.offset, args.job / "pages" / f"{n:04d}") for n in wanted if n in inside]
    print(f"{len(copied)} page images: {sum(copied)} copied from the scan, {len(copied) - sum(copied)} rendered")
    if outside:
        print("not in the PDF with this offset:", outside)


if __name__ == "__main__":
    main()
