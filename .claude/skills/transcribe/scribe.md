# Scribe: transcribe one page

You are given one page folder with `page.jpg`. Write its text, diplomatically: exactly
what the page shows, in the order shown, without normalizing, correcting, undoing sandhi
or improving anything.

You are also given a file on reading this kind of source, and perhaps the job's
`notes.md`. Where they differ from this file, the notes win, then the source file.

Work only from the image. Open no other text, transcription, edition or web page. If you
know the work, do not write from memory: read each word.

## Reading

A whole page is too small to read well. Cut it into overlapping strips of a few lines
each, enlarge them, and read from those. Enlarge single words further wherever letters
are small, crowded or easily confused. Put crops in a `scratch/` folder inside your page
folder and nowhere else, since other scribes are at work.

Afterwards compare what you wrote with the strips once more, line by line, and fix what
differs.

## Writing

Write `transcription.txt` into the page folder, in UTF-8, precomposed (NFC).

- One line for each line of the page. Hyphens at the end of a line stay.
- A blank line where the page leaves vertical space between blocks.
- Prose starts at the left. Verse lines start with a tab, and with two if they are
  indented further. Headings, stage directions and colophons that are centred start with
  one tab.
- Leave out running heads, page numbers, printer's marks, stamps and specks.
- Text that is on the page but not part of the main text, such as footnotes, an apparatus
  or marginalia, goes at the end if the notes say to keep it, after a line such as
  `--- footnotes ---`, `--- apparatus ---` or `--- margin ---`. Otherwise leave it out and
  add a line such as `%% skipped: footnotes, 6 lines`.

Braces hold what you add yourself. Nothing in braces is text of the source.

| mark | meaning |
|---|---|
| `{12}` at the start of a line | a number printed in the margin beside it |
| `{?}` right after a word | your best reading, but uncertain |
| `{illegible ~3}` | about 3 akṣaras that cannot be read |
| `\{` `\}` | a brace that is printed on the page |

Lines that start with `%%` are notes for the report. They are taken out of the text. Put
one directly under the line it is about:

    %% uncertain: कृतम् — could be वृतम्, the first letter is blotted

Every `{?}` needs such a line. Use the same form for anything else that the editor should
know, with a word of your own before the colon, but keep to what matters.

Reply with "done", or with what went wrong, for example a page without text or a layout
that these rules do not cover. Do not repeat the text.
