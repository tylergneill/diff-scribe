# diff-scribe

A Sanskrit-focused framework for using Claude to improve digital texts.

It continues [sane-diff](https://github.com/tylergneill/sane-diff) and
claude-sanskrit-scribe in one tool. **v0 is in progress.** `prepare` and
`reconcile` are there; the other skills listed below are planned.

## Three jobs

What you hand over decides the job. Each further text means less of the page for
Claude to read.

| | image | base | suggester | job | when Claude looks at the page |
|---|---|---|---|---|---|
| 1 | ✓ | | | `transcribe`: full-page transcription | everywhere (most tokens) |
| 2 | ✓ | ✓ | | `proofread`: selective proofreading | where something in the base looks wrong |
| 3 | ✓ | ✓ | ✓ | `reconcile`: diff reconciliation | where the two texts disagree (fewest tokens) |

- The **image** is the source: a scanned edition, a manuscript, or pages
  captured from an online reader.
- The **base** is the text being improved.
- The **suggester** is a second, independent text of the same pages, such as
  an OCR.

In `proofread`, Claude reads the base, not the page. Only where it suspects that
something is off does it zoom into the image, read that spot, and perhaps suggest
a change.

The jobs can follow one another. A transcription can be the base or the suggester
of a reconciliation. Reconciling cannot find an error that both texts share;
proofreading afterwards can.

## Using it

You need [Claude Code](https://claude.com/claude-code), Python 3.9 or later, and
poppler for the page images (`brew install poppler`).

In this folder, run:

    make run

Claude Code opens with a short welcome that says what to supply for each job. Answer
with what you have and what you want, for example:

> Reconcile ~/texts/hjm.txt with the OCR in ~/texts/hjm_ocr.txt. The pages are in
> ~/texts/hjm.pdf, which starts at printed page 41.

Claude sets up a folder for the text under `work/`, asks about anything it needs
to know, and proposes changes to your files before it makes any. The result is
`corrected.txt`, to compare with your base in a diff viewer such as Meld, and
`report.tsv`, which gives the source of every reading.

Reconciling uses one agent per page, so try two pages first to see what a page
costs you.

## Skills

Everything is a skill, a folder in `.claude/skills/` with instructions and the
helper scripts they use. The scripts have no fixed interface; Claude runs them, or
adapts them to the text at hand.

| skill | for | state |
|---|---|---|
| `welcome` | what `make run` opens with | ready to try |
| `transcribe`, `proofread` | jobs 1 and 2 | planned |
| `reconcile` | job 3 | ready to try |
| `prepare` | job folder, page images, lining texts up | started |
| `check-sanskrit` | characters, n-grams, meter | planned |
| `devanagari-print`, `manuscript`, `clay-epub` | reading one kind of source | planned |
