#!/usr/bin/env python3
"""Empty a finished job folder, except for what is kept for the record.

  clean_up.py JOB

Deletes the copies of the inputs (image.pdf, base.txt, suggester.txt), workflow.js and
JOB/pages and JOB/tasks, which hold the page images and the scribes' work. Everything
else stays: the result (reconciled.txt, proofread.txt or transcribed.txt), report.tsv,
notes.md, and any file this script does not know.
"""

import argparse
import shutil
import sys
from pathlib import Path

DELETED = ("image.pdf", "base.txt", "suggester.txt", "workflow.js")
RESULTS = ("reconciled.txt", "proofread.txt", "transcribed.txt")

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("job", type=Path)
job = ap.parse_args().job

if not (job / "report.tsv").exists() or not any((job / r).exists() for r in RESULTS):
    sys.exit(f"{job} has no result and report yet, so nothing was deleted")
for name in DELETED:
    (job / name).unlink(missing_ok=True)
for name in ("pages", "tasks"):
    if (job / name).exists():
        shutil.rmtree(job / name)
print("kept:", ", ".join(sorted(p.name for p in job.iterdir())))
