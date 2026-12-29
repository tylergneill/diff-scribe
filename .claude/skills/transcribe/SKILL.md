---
name: transcribe
description: Transcribe page images of a Sanskrit source in full, print or manuscript, into a page-marked text with a report of doubtful readings. Use when the user has page images and no text.
---

# Transcribe

Input: page images only. Scribes read every line, so this is the job that costs the most
tokens. If the user might have a text of the pages after all, or can get one by OCR,
say that `proofread` or `reconcile` would cost less.

## 1. Set up the job

Follow the `prepare` skill. You need `text_data/NAME/` with `image.pdf`, or the pictures
themselves in the page folders, and `notes.md`.

**Find out what the source is by looking.** The user need not say. Open the first page
with text and one from the middle, and choose the skill that tells scribes how to read it:

| the pages show | skill |
|---|---|
| Devanagari type | `devanagari-print` |
| Sanskrit in roman type with diacritics | `roman-print` |
| roman type with `\|` inside compounds: the Clay Sanskrit Library | `clay-print`, which has its own way of doing step 2 |
| handwriting, in any script | `manuscript` |

Tell the user in a sentence what you take it to be, script included, and go on unless
they object. If none fits, say so, and agree on the rules with the user in `notes.md`.

Ask only what the pages cannot tell you. Usually that is one question, and only if the
pages have such things: should footnotes, apparatus or a commentary be kept?

`notes.md` goes to every scribe. Put in a few lines what the source is, which parts of
the page to keep and which to leave out, and anything special about its layout.

## 2. Send out the scribes

    python3 .claude/skills/transcribe/scripts/transcribe.py pages text_data/NAME

This lists the pages to do. Send out the scribes as `prepare` says, with this folder's
`scribe.md`, the skill for the source, and `notes.md`. A page is done when it has a
`transcription.txt`.

After the first two pages, compare them with the images yourself. If the scribes made
the same mistake twice, or handled the layout in different ways, add a line to
`notes.md` before the rest go out.

For a text that matters, offer a second round: another scribe for each page, with
`verify.md` in place of `scribe.md`. It costs about as much again.

## 3. Write the result

    python3 .claude/skills/transcribe/scripts/transcribe.py report text_data/NAME

- `transcription.txt`: all pages, under markers such as `=== 12 ===`. It can be the base
  or the suggester of another job.
- `report.tsv`: every doubtful reading, and what was left out, with page and line.

## What to say in the chat

The counts that `report` prints, the two file names, and anything that puts the result in
doubt: lines marked PROBLEM, pages that failed, a layout that the rules did not cover.
Leave the doubtful readings to the report.
