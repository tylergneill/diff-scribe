---
name: devanagari-print
description: How to read printed Devanagari, from old metal type to modern typesetting. For the scribes of transcribe, proofread and reconcile.
---

# Printed Devanagari

For printed editions in Devanagari type, from 19th-century metal type
(Nirṇayasāgara, Kāvyamālā, Benares) to modern digital typesetting.
The sections Characters and Layout are for transcribing. When you check an existing
text, its own script and conventions stay as they are; use only the section on letters
that are easily confused.

A transcription is in Devanagari Unicode, as printed. Conversion to IAST happens later.

## Characters

- Write what is printed, letter by letter, as standard Unicode Devanagari:
  conjuncts as consonant + virāma + consonant (`क्ष`, `ज्ञ`, `द्ध`, `र्य`);
  a word-final virāma only where printed (`वाक्`, `भगवन्`).
- Visarga is always `ः` (U+0903), even where old type makes it look like a
  colon (`ततः`, not `तत:`).
- Daṇḍas: `।` (U+0964) and `॥` (U+0965); never `|`, `||`, or two `।`. Write
  one space before them and between them and a verse number, however narrow the gap in print,
  so that every page comes out the same.
- Avagraha `ऽ` only where printed. Anusvāra `ं` vs candrabindu `ँ` vs a
  nasal consonant, exactly as printed (`संगीत` and `सङ्गीत` are different).
- Numerals as printed: Devanagari digits `१२३` or Arabic `123`.
- Word spacing as printed. Compounds printed solid stay solid; a printed
  space inside a word (justification) is still one word.
- Punctuation as printed: quotation marks, hyphens, dashes `—`, brackets.

## Letters that old and worn type confuses

Check these pairs every time: ब/व, घ/ध, भ/म, ङ/ड/ड़, ष/प, थ/य, ख/रव,
ण/ग, त/न in conjuncts (`त्त`/`त्न`/`न्न`), `स्त`/`स्न`, `द्ध`/`द्व`/`द्ब` (in ब a stroke
crosses the loop, also when it is the small lower part of a conjunct),
`ह्म`/`ह्न`, `ष्ट`/`ष्ठ`, `ञ्ज`/`ञ्च`, repha `र्` above vs `ृ` below,
`ृ`/`ॄ`, `ि`/`ी` length, `े`/`ै`, `ो`/`ौ`, and dropped or broken
vowel signs and anusvāras. If type is broken, write the letter the remaining
strokes show and mark it as uncertain.

## Layout

- Speaker labels (often bold) and the dash after them, as printed:
  `सखी—हला जाणइ, ...`. Do not mark bold unless the notes ask.
- Stage directions: as printed, with their brackets; a centred stage
  direction gets one tab.
- Verse numbers as printed: `॥ ३ ॥`, `॥ ४१ ॥`.
- Footnote calls in the text: write a superscript or raised mark as `^` plus
  the mark as printed: `सूत्रम्^१`, `कृतम्^(क)`. A call printed on the line,
  like `(क)`, stays as printed.
- Margin line numbers: `{5}` at the start of the line they stand beside.
- Footnotes and apparatus below the rule are not main text: leave them out with a
  `%% skipped` line, unless the notes say to keep them.
