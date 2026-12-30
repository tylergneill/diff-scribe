# diff-scribe

A Sanskrit-focused framework for using Claude to improve digital texts.

It continues [sane-diff](https://github.com/tylergneill/sane-diff) and
claude-sanskrit-scribe in one tool. **v0 is in progress.** `reconcile` gives the
same output as sane-diff, which has been used on whole volumes. `transcribe` and
`proofread` are **experimental**: they have been tried on only a few pages of clean,
modern Devanagari print. The exception is the Clay Sanskrit Library, where `transcribe`
uses the instructions with which claude-sanskrit-scribe did a full volume. One of the
skills listed below is still planned.

## Three jobs

What you hand over decides the job. Each further text means less of the page for
Claude to read.

| | image | base | suggester | job | when Claude looks at the page |
|---|---|---|---|---|---|
| 1 | ✓ | | | `transcribe`: full-page transcription | everywhere (most tokens) |
| 2 | ✓ | ✓ | | `proofread`: selective proofreading | where something in the base looks wrong |
| 3 | ✓ | ✓ | ✓ | `reconcile`: diff reconciliation | where the two texts disagree (fewest tokens) |

- The **image** is the source: a scanned edition or a manuscript.
- The **base** is the text being improved.
- The **suggester** is a second, independent text of the same pages, such as
  an OCR.

In `proofread`, Claude reads the base, not the page. Only where it suspects that
something is off does it zoom into the image and read that spot. Where the page has
something else, it corrects the text. Where the print itself looks wrong, it leaves the
text alone and puts its suggestion in the report.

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

Claude sets up a folder for the text under `text_data/`, asks about anything it needs
to know, and proposes changes to your files before it makes any. The result is
`transcribed.txt`, `proofread.txt` or `reconciled.txt`, after the job, and `report.tsv`,
which lists every reading that was decided, checked or left in doubt. If there was a base,
compare it with the result in a diff viewer such as Meld.

You need not say what kind of source it is. Claude looks at the pages, tells you what
it takes them to be, and gives the agents the rules for reading that kind.

When you are happy with a result, Claude can clean up its folder. The result, the report
and your notes stay; the page images and the copies of your files go. All of `text_data/`
is ignored by git.

Every job uses one agent per page. `transcribe` and `proofread` do two pages first, so
that you see what a page costs before the rest go out. `reconcile` works as sane-diff did,
with the same prompt, and does all pages at once; name a few pages to try it out.

## Skills

Everything is a skill, a folder in `.claude/skills/` with instructions and the
helper scripts they use. The scripts have no fixed interface; Claude runs them, or
adapts them to the text at hand.

| skill | for | state |
|---|---|---|
| `welcome` | what `make run` opens with | ready to try |
| `reconcile` | job 3 | ready to use |
| `transcribe`, `proofread` | jobs 1 and 2 | experimental |
| `prepare` | what every job starts and ends with: job folder, page images, clean-up | ready to use |
| `check-sanskrit` | characters, n-grams, meter | planned |
| `devanagari-print`, `roman-print`, `manuscript` | reading one kind of source, in jobs 1 and 2 | experimental |
| `clay-print` | transcribing the Clay Sanskrit Library in its own notation | ready to use |
| `clay-to-iast` | turning Clay notation into plain IAST | ready to try |
