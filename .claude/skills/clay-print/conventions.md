# CSL page transcription conventions

Diplomatic transcription of the Sanskrit/Prakrit text pages of a Clay Sanskrit
Library (CSL) volume, read from page images.

The goal is to record exactly what is printed, in CSL notation. Do not normalize,
de-sandhi, correct apparent typos, or "improve" anything.

## File layout

- One file per printed page, at the path your task gives.
- First line: `=== N ===` with the printed page number (e.g. `=== 4 ===`).
- Omit the running head.
- Footer: the printed page number is already in the header line; if the footer
  also lists endnote references (e.g. `6    1.9`), record them on a last line as
  `%% notes: 1.9` (comma-separated as printed, e.g. `%% notes: 1.45, 1.49`).
  If there are no note references, write no `%%` line.

## Lines

- Keep every printed line as one line, in order. Keep end-of-line hyphens exactly
  as printed (`vyā-` then `pār’|ântarita...` on the next line).
- Keep blank lines between blocks (speeches, verses, stage directions,
  paragraphs) where the print has vertical space.
- Prose: no leading indentation (ignore the hanging indent of continuation lines).
- Verse: prefix each printed line with tabs according to its visual indent level:
  the leftmost verse lines get one tab, lines indented one step further get two
  tabs, a further step three tabs.
- Centered stage directions / colophons / section headings: one tab, no extra
  spacing. Only lines that are visibly centered get this tab: an entrance line
  printed flush left (e.g. `_tataḥ praviśati rājā_ VIVEKO MATIŚ _ca._`) is prose
  and gets no tab.

## Chāyā section (if the volume has one)

- Every page (odd and even) is a text page.
- The heading `CHĀYĀ` is written on its own line with one tab; the italic
  English introduction below it is transcribed as one italic prose paragraph
  (with `_…_`, keeping its small roman insertions outside the underscores).
- Each entry begins with its act.unit reference from the left margin, in
  braces, exactly like a margin unit number: `{1.9} eṣ” âsmi. ...`.
  Continuation lines of an entry have no indentation. A page that begins in
  the middle of an entry starts with the continuation line, without braces.
- Keep a blank line between entries only where the print shows vertical space.
- Verses inside an entry follow the verse rules (tabs by indent level).

## Settled cases

- A colon after an italic stage direction that follows a speaker goes outside
  the underscores: `NAṬĪ _(sa|vismayam)_: ⌜...`.
- A speaker in small caps followed directly by an italic action with no colon is
  written as printed: `RĀJĀ _sa|lajjam adho|mukhas tiṣṭhati._`.
- Apparent misprints are kept exactly (e.g. `kṣiti|vbhujo`, `Mandal’|`).
- Verse numbers of a verse split by interruption are written without italics
  markers: `[33ab]`, `[33cd]`.
- Verse indents: pāda-starting lines get 1 or 2 tabs; wrapped continuation
  lines at the deepest indent get 3 tabs. A verse printed one pāda per line
  with only two indents uses 1 and 2 tabs.

## Marks

- Margin unit numbers (e.g. `1.5`, `1.10`, `1.100`) go at the very start of the
  line they stand beside, in braces: `{1.5} SŪTRA|DHĀRAḤ: alam ...`.
  For a verse line: `{1.20}` then the tabs, e.g. `{1.20}\tso ’pi sva|vīryād ...`.
- Verse numbers stay as printed: `[3]`, `[11]`.
- Small-caps words (speaker names, NEPATHYE, character names in stage
  directions) are written in UPPERCASE with their diacritics:
  `SŪTRA|DHĀRAḤ`, `NAṬĪ`, `KĀMAḤ`, `RATIḤ`, `NEPATHYE`, `RĀJĀ`, `MATIḤ`.
- Italics: wrap each italic stretch in underscores, closing at the end of a line
  and reopening on the next line if it continues: `_(parikramya, nepathy’|âbhi-_`
  / `_mukham avalokya)_ ārye! itas tāvat!`.
- Prakrit-passage corner brackets: opening `⌜` (U+231C), closing `⌟` (U+231F),
  exactly where printed.

## Characters (use precomposed Unicode, NFC)

- Compound separator: `|` (vertical bar), exactly where printed, including the
  wider-spaced ` | ` in justified lines (write it as plain `|`, no spaces).
- Sandhi marks: `’` (U+2019, after a word whose final vowel was short / avagraha
  as in `’smi`) and `”` (U+201D, long final vowel), exactly as printed.
- Circumflexed vowels marking vowel sandhi: `â ê î ô û` and the like
  (e.g. `âi`, `âu`), including capitals `Â Ô`.
- IAST: ā ī ū ṛ ṝ ḷ ṃ ḥ ṅ ñ ṭ ḍ ṇ ś ṣ (and capitals). Note `ṃ` is m with dot
  below (U+1E43). Look carefully for dots below and macrons.
- Quotation marks: `«` `»` as printed. Dashes: `—` (em dash) as printed.
- Diaeresis as printed (e.g. `jaï`, `ayyaütto`).
- Punctuation (. , ; : ! ?) exactly as printed.

## Uncertainty

- If a character is genuinely unclear, write your best reading and append `{?}`
  directly after the word, then add a final line
  `%% uncertain: <word> — <what is unclear>` (one per item).

## Independence

- Work only from the page image. Do not consult any other transcription,
  e-text, Word file, or prior version of this text.
