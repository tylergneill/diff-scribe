---
name: prepare
description: Get texts and page images ready for transcribe, proofread or reconcile. Sets up the job folder, extracts page images from a PDF, and cleans or realigns texts with the user's agreement.
---

# Prepare

## The job folder

Each text has a folder of its own, `text_data/NAME/`, which git ignores. Copy the user's
files into it and never change the originals.

| file | what it is |
|---|---|
| `image.pdf` | the pages |
| `base.txt` | the text being improved, if there is one |
| `suggester.txt` | the second text, if there is one |
| `notes.md` | what the scribes need to know about these texts |
| `pages/0012/` | one folder per page, for its image and the scribes' work |
| `tasks/` | only for some jobs: the scribes' task files |

## Page images

    python3 .claude/skills/prepare/scripts/page_images.py text_data/NAME --offset 0

The folder numbers follow the page markers in the texts. If the markers give
printed page numbers and the PDF starts elsewhere, pass
`--offset` = PDF page - printed page. Check the offset by eye on the first and the
last page before anything else runs.

If the user has a folder of pictures instead of a PDF, copy each one, as a JPEG, to
`pages/0012/page.jpg` under its page number.

## Changing a text

Compare the texts with each other and with a few pages. Then say what you would
change and why, and wait for the user's agreement before you apply it. Work on the
copies in `text_data/NAME/`, with a script rather than by hand, and check afterwards
that nothing else changed.

Two texts line up when they have the same page markers, the same lines in the same
order, and the same script. For work on Devanagari pages, that means Devanagari.

## Sending out the scribes

This is for `transcribe` and `proofread`; `reconcile` has its own way.

Every job gives each page to its own sub-agent, all in parallel, with nothing about any
other page. For a new text, start with two pages that have plenty on them. Tell the user
when they are done, and wait for their word before you run the rest.

Use the Workflow tool with `scribes.js` in this folder; its first lines say what to pass.
One workflow runs only about nine agents at a time, so for many pages start several at
once, up to 25 agents in all unless the user names another number. Without the Workflow
tool, start sub-agents with the same one-line prompt.

Do not do a scribe's work yourself. After an interruption, run the job's script again: it
lists the pages that are left. Try a failed page once more, then leave it and tell the
user.

## Cleaning up

When the result is written, offer to clean up once the user is happy with it:

    python3 .claude/skills/prepare/scripts/clean_up.py text_data/NAME

This keeps the result, `report.tsv` and `notes.md`, and deletes the page images, the
scribes' work, and the copies of the user's files. Nothing can be redone or changed in
that job afterwards, so run it only when the user says so. If `base.txt` was changed
during preparation, say that this version goes too.
