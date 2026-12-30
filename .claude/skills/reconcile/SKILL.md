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

`notes.md` goes to every scribe. If the user has one, copy it unchanged. Otherwise write
it with the user, in a few lines:

- what each text is, and how it was made
- what its markup means, and which errors it is prone to

The scribes keep the base unless the page shows otherwise. That is on purpose: do not
weaken it in the notes, whatever the base is, unless the user says so.

## 2. Find the disagreements

    python3 .claude/skills/reconcile/scripts/reconcile.py diff text_data/NAME

Read what it prints before you go on.

- **Badly aligned** (lines far apart, different numbers of lines, pages in only
  one text): fix that first, with `prepare`.
- **One trivial difference many times over**, such as spacing before a daṇḍa:
  propose a clean-up to the user, and make it only if they agree. It is cheaper
  than asking the scribes the same question on every page.

## 3. Send out the scribes

`diff` has written a workflow script with the scribes' prompt and the notes built in, and
printed one JSON list of page folders per line. If the notes change, run it again. In a
single message, start one Workflow for each line, all at once, each with the printed
script's absolute path as `scriptPath` and that line as `args`. If the user names pages,
pass `--pages 3-5` to `diff` every time; if they name a number of agents, `--workers`.

Each scribe gets one page and nothing else. Do not paraphrase the prompt, add advice of
your own, or pass on anything learned from another page. Decide no item yourself.

A page is done when it has a `verdicts.json`. When the workflows return, run `diff` again
and start what is left. Try a failed page once more, then leave it and tell the user.
Never do the page yourself or write a placeholder.

## 4. Write the result

    python3 .claude/skills/reconcile/scripts/reconcile.py report text_data/NAME

- `reconciled.txt`: the base with every decision applied, to compare with the base
  in Meld.
- `report.tsv`: every disagreement with both readings, the reading chosen, its
  source (base, suggester or scribe) and the scribe's note. The scribes also give a
  confidence, because their prompt relies on it. It stays in `verdicts.json`; do not
  report it.

To change a decision, edit that page's `verdicts.json` and run `report` again.

## What to say in the chat

The counts that `report` prints, the two file names, and anything that puts the
result in doubt: lines marked PROBLEM, pages that failed, images that did not match
their page, notes that turned out wrong. Leave the readings to the report.
