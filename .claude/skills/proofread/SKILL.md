---
name: proofread
description: Proofread a text against its page images selectively. Claude reads the text, opens the page only where something looks wrong, corrects the text and logs every spot in a report. Use when the user has page images and one text of them.
---

# Proofread

Input: page images and a **base**, the text being improved. Scribes read the base,
not the page, and zoom into the page only where they suspect an error. A wrong
reading that makes good sense is therefore missed. A second text and `reconcile` find
those.

## 1. Set up the job

Follow the `prepare` skill. You need `text_data/NAME/` with `base.txt`, `image.pdf` and
`notes.md`. The base needs page markers but may be in another script than the page.

In `notes.md`, say in a few lines what the text is and how it was made, what its markup
means, and which errors it is prone to.

To proofread the result of another job, make a new job folder with that job's
`corrected.txt` or `transcription.txt` as `base.txt`.

## 2. Send out the scribes

    python3 .claude/skills/proofread/scripts/proofread.py pages text_data/NAME

This writes each page's `text.txt` and lists the pages to do. Send out the scribes as
`prepare` says, with this folder's `scribe.md`, the `notes.md`, and the skill for the
kind of source (`devanagari-print`, `roman-print`, `clay-print` or `manuscript`). A page is done when
it has a `checks.json`.

## 3. Write the result

    python3 .claude/skills/proofread/scripts/proofread.py report text_data/NAME

- `corrected.txt`: the base with the corrections made, to compare with the base in Meld.
- `report.tsv`: every spot that a scribe checked, with its result. `corrected`: the text
  did not match the page, and now does. `misprint`: the print itself looks wrong; the text
  still has what is printed, and `reading` has the suggestion. `kept`: fine after all.
  `unclear`: the page could not be made out.

To change a decision, edit that page's `checks.json` and run `report` again.

## What to say in the chat

The counts that `report` prints, the two file names, and anything that puts the result in
doubt: lines marked PROBLEM, pages that failed, images that did not match their page.
Leave the readings to the report.
