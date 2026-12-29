---
name: roman-print
description: How to read Sanskrit printed in roman type with diacritics. For the scribes of transcribe, proofread and reconcile.
---

# Sanskrit in roman type

For editions printed in Latin script with IAST-style diacritics (scholarly
editions, journal articles, critical texts).

These rules are for transcribing. When you check an existing text, its own conventions
stay as they are.

## Characters

- Write every letter with its diacritics exactly as printed, in precomposed
  Unicode: ā ī ū ṛ ṝ ḷ ḹ ṃ ḥ ṅ ñ ṭ ḍ ṇ ś ṣ and capitals.
- Keep the edition's own variants instead of "fixing" them: `ṃ` (dot below)
  vs `ṁ` (dot above), `ṛ` vs `r̥`, `ṣ` vs `ş`, `ś` vs `ç`. Look at each.
- Avagraha / elision apostrophe as printed (`’` or `'`); daṇḍas as printed
  (`|`, `||`, or `।`, `॥` if the edition uses them).
- Brackets of all kinds exactly as printed: `[ ]`, `( )`, `⟨ ⟩`, `‹ ›`,
  `{ }` (literal braces as `\{ \}`), and the editor's sigla and markers
  inside them, e.g. manuscript folio markers `(2v3:)`.
- Footnote calls: superscript numbers as `^` plus the number: `prārabdhasya^64`.
- Italics: wrap italic stretches in underscores `_…_`, closing at the end of
  a line and reopening on the next. Small caps: UPPERCASE.

## Layout

- Margin numbers (line numbers, verse or section numbers): `{69}` at the
  start of the line. Keep ranges as printed: `{4–75}`.
- Running heads (author name, short title, page and bracketed page numbers)
  are omitted, except that a second page numbering printed in the head
  (e.g. `[20]` next to `104`) is recorded as `%% head: [20]`.
- Footnotes and apparatus below the rule are not main text: leave them out with a
  `%% skipped` line, unless the notes say to keep them.
