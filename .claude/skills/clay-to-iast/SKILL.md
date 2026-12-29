---
name: clay-to-iast
description: Turn a transcription in the notation of the Clay Sanskrit Library into plain IAST. Use after clay-print, or when the user has a text in Clay notation.
---

# Clay to IAST

    python3 .claude/skills/clay-to-iast/scripts/clay_to_iast.py text_data/NAME/transcription.txt

It reads a text written by the rules in `clay-print/conventions.md`, never changes it, and
writes `iast.txt` beside it. Only the notation inside the words changes: sandhi that Clay
marks is joined (`pār’|ântarita` becomes `pārāntarita`), compound bars and capitals go. The
pages, lines, margin numbers, italics and punctuation stay as they were transcribed, so the
result can be the base or the suggester of another job.

Where a word runs on into the next line, the line ends with a hyphen, also where Clay has
only a bar or a sandhi mark there.

Look at every line marked PROBLEM: it has a sandhi mark that no rule covers. Compare a few
verses with the transcription.

If the user wants another layout, such as whole paragraphs or marks of their own for
speakers and stage directions, make it from `iast.txt` in a separate step.
