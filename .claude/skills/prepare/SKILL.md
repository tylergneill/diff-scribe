---
name: prepare
description: Get texts and page images ready for transcribe, proofread or reconcile. Sets up the job folder, extracts page images from a PDF, and cleans or realigns texts with the user's agreement.
---

# Prepare

## The job folder

Each text has a folder of its own, `work/NAME/`, which git ignores. Copy the user's
files into it and never change the originals.

| file | what it is |
|---|---|
| `image.pdf` | the pages |
| `base.txt` | the text being improved, if there is one |
| `suggester.txt` | the second text, if there is one |
| `notes.md` | what the scribes need to know about these texts |
| `pages/0012/` | one folder per page, for its image and the scribes' work |

## Page images

    python3 .claude/skills/prepare/scripts/page_images.py work/NAME --offset 0

The folder numbers follow the page markers in the texts. If the markers give
printed page numbers and the PDF starts elsewhere, pass
`--offset` = PDF page - printed page. Check the offset by eye on the first and the
last page before anything else runs.

If the user has a folder of pictures instead of a PDF, copy each one, as a JPEG, to
`pages/0012/page.jpg` under its page number.

Delete the images with `--clean` when the user is finished with the text.

## Changing a text

Compare the texts with each other and with a few pages. Then say what you would
change and why, and wait for the user's agreement before you apply it. Work on the
copies in `work/NAME/`, with a script rather than by hand, and check afterwards
that nothing else changed.

Two texts line up when they have the same page markers, the same lines in the same
order, and the same script. For work on Devanagari pages, that means Devanagari.
