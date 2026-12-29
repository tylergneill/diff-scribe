---
name: reconcile
description: Settle the disagreements between two texts of the same pages (a base and a suggester) by looking at the page images, and write a corrected text and a report. Use when the user has page images and two texts, such as an e-text and an OCR, or two OCRs.
---

# Reconcile

Input: page images, a **base** and a **suggester**. Scribes look at the page only
where the two disagree. An error that both texts share is not found here; that is
what `proofread` is for.

## 1. Set up the job

Follow the `prepare` skill. You need `text_data/NAME/` with `base.txt`,
`suggester.txt`, `image.pdf` and `notes.md`, both texts in the script of the page
and with the same page markers.

`notes.md` goes to every scribe. Write it with the user, in a few lines:

- what each text is, and how it was made
- what its markup means, and which errors it is prone to
- which text to keep when the page is unclear. The scribes keep the base unless
  the notes say otherwise. That is right for a base that a person prepared, and
  wrong for one that is raw OCR: then write that neither has the benefit of the
  doubt.

## 2. Find the disagreements

    python3 .claude/skills/reconcile/scripts/reconcile.py diff text_data/NAME

Read what it prints before you go on.

- **Badly aligned** (lines far apart, different numbers of lines, pages in only
  one text): fix that first, with `prepare`.
- **One trivial difference many times over**, such as spacing before a daṇḍa:
  propose a clean-up to the user, and make it only if they agree. It is cheaper
  than asking the scribes the same question on every page.

## 3. Send out the scribes

As `prepare` says, with this folder's `scribe.md`, the `notes.md`, and the skill for the
kind of source (`devanagari-print`, `roman-print` or `manuscript`). Do not decide any
item yourself. A page is done when it has a `verdicts.json`; `diff` lists what is left.

## 4. Write the result

    python3 .claude/skills/reconcile/scripts/reconcile.py report text_data/NAME

- `corrected.txt`: the base with every decision applied, to compare with the base
  in Meld.
- `report.tsv`: every disagreement with both readings, the reading chosen, its
  source (base, suggester or scribe) and the scribe's note.

To change a decision, edit that page's `verdicts.json` and run `report` again.

## What to say in the chat

The counts that `report` prints, the two file names, and anything that puts the
result in doubt: lines marked PROBLEM, pages that failed, images that did not match
their page, notes that turned out wrong. Leave the readings to the report.
