---
name: clay-print
description: How to transcribe Clay Sanskrit Library (CSL) volumes in their own notation, with compound bars, sandhi marks, margin numbers and Prakrit brackets. Use within transcribe, or proofread, when the pages are from a Clay volume.
---

# Clay Sanskrit Library

`conventions.md` has the rules for the page, and `task.md` is the scribe's whole
instruction. Both come from claude-sanskrit-scribe, where they were used on a full
volume. For these books they take the place of the `scribe.md` in `transcribe`.

## Which pages

In a Clay volume the Sanskrit is on the left, on even pages, and the English faces it. So
`--pages 4-44/2` is the Sanskrit of pages 4 to 44. Leave out blank pages and pages with
only an ornament between chapters. A chāyā at the back has text on every page.

If there are separate pictures of the top and bottom half of a page, in more detail than the
whole, put them beside it as `page_a.png` and `page_b.png`. A `page.png` is used rather
than a `page.jpg`.

## Transcribing

Steps 1 and 3 are those of `transcribe`. For step 2:

    python3 .claude/skills/clay-print/scripts/tasks.py text_data/NAME --title "TITLE" --pages 4-44/2

This writes one task for every three pages and prints the files. Send out the scribes as
`prepare` says, passing these files as `tasks`. Start with one task, compare its pages
with the images, and then pass the best of them as `--example` to the rest. A finished
page of another Clay volume will do as well, from the start.

Put into `notes.md` only what is special about the volume or the pages, for example that
page 42 ends the act with a colophon. It is added to every task.

The report also lists the endnote references that Clay prints at the foot of a page, as
`notes`.

The result is in Clay's notation. `clay-to-iast` turns it into plain IAST.

## Proofreading

Give the scribes `conventions.md` as the skill for the source. If the base is in plain IAST
and not in Clay's notation, say so in `notes.md`: then the notation is not an error.
