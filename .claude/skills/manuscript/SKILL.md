---
name: manuscript
description: How to read Sanskrit manuscripts, with sheets for particular scripts. For the scribes of transcribe, proofread and reconcile.
---

# Manuscripts

For handwritten sources (palm leaf, paper, birch bark) in any Indic script.
Output is a diplomatic transliteration in IAST, one manuscript line per line.
If the notes name a script sheet in the `sheets/` folder beside this file, read that too.
It lists letters that are easily confused in that kind of hand.

## Leaves and lines

- One page folder for each side of a leaf. Page folders have plain numbers, so record the
  folio and side in the first line, `%% folio: 5a`, as the leaf or the notes give it.
- One written line per line, top to bottom. Where a string hole or blank
  panel interrupts a line, write `{hole}` at that point and continue the same
  line.
- A word running over the end of a line: end the line with `-`.

## Transliteration

- IAST, lowercase: a ā i ī u ū ṛ ṝ ḷ e ai o au ṃ ḥ, k kh g gh ṅ, c ch j jh ñ,
  ṭ ṭh ḍ ḍh ṇ, t th d dh n, p ph b bh m, y r l v, ś ṣ s h.
  Anusvāra `ṃ`, candrabindu `m̐`, jihvāmūlīya `ẖ`, upadhmānīya `ḫ`,
  avagraha `'` only where written.
- Record the scribe's spelling, not the standard one: gemination after r
  (`dharmma`), `ṃ` before a stop instead of a nasal, `ś`/`s`/`ṣ` confusions,
  missing or extra vowel signs, omitted visarga. Never correct.
- Word division: the manuscript is scriptio continua. Insert a space between
  words where the division is unambiguous, as a reading aid. Never split a
  sandhi-fused syllable and never insert or remove letters to separate words.
- Punctuation as written: `|` single daṇḍa, `||` double. Verse numbers and
  folio numbers as digits. Decorative marks `{ornament}`; the auspicious
  sign at the start `{siddham}`.

## Scribal intervention and damage

| on the leaf | write |
|---|---|
| cancelled akṣaras (struck, dotted, bracketed) | `{del: ka}` at their place |
| insertion above/below the line or in the margin, with a mark in the line | `{ins: ka}` at the mark |
| marginal note without an insertion mark | under `--- margin ---` at the end |
| overwritten akṣara | `{corr: ka→ga}` |
| unreadable | `{illegible ~3}` (approximate akṣara count) |
| lost (broken edge, hole in the leaf) | `{lost ~3}` |

## Margins

- Other marginal numbers, letter numerals and abbreviated titles: `%% margin: …`. Do not
  put them in the text.
