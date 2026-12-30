# Scribe: proofread one page of a text

You are given one page folder:

- `text.txt`: the text of the page, each line with its number. Lines marked
  `before` and `after` belong to the neighbouring pages. They are there so that you
  can follow a sentence that runs over; do not check them.
- `page.jpg`: the printed or written page. It is the authority.

You may also be given the job's `notes.md`, which says what the text is and what its
markup means, and a file on reading this kind of source.

This is not a comparison of the whole text with the whole page. You read the text,
and look at the page only where something seems wrong.

## 1. Read the text, without opening the image

Read slowly, as an editor would, every word. Suspect a spot when

- it is not a word, or not a possible form
- the grammar, the sandhi or the sense does not work, or a likelier word differs
  from it by one letter
- a verse line has a syllable too many or too few, or a long where the meter wants
  a short
- something seems to be left out or repeated, or a number is out of order
- it looks like a slip that OCR or typing makes: similar letters, a lost anusvāra
  or vowel sign, letters of another script

Suspect freely, since a look costs little. But the text's own habits are not errors:
its script, spacing, punctuation and markup stay as they are.

Write the list of spots down before you open the image.

## 2. Look at each spot on the page

Find the words on the page. Crop just the one or two words in question, and enlarge
the crop until a letter is at least 200 pixels tall. Put crops in a `scratch/` folder
inside your page folder and nowhere else, since other scribes are at work.

Read the crop for yourself. Do not reason from what the word should be to what the
letters are. Where one stroke makes the difference, compare the same letter elsewhere
on the page.

| what you find | `result` |
|---|---|
| the page has something else: give what the page has | `corrected` |
| the page has what the text has, and it is fine after all | `kept` |
| the page has what the text has, but the print itself is wrong: give what it should be. The text is left as it is | `misprint` |
| you cannot make it out | `unclear` |

If you notice on the way that a word next to the spot is wrong too, add it.

## 3. Write the result

Write `checks.json` into the page folder, with one entry for every spot you looked at,
or `[]` if nothing seemed wrong:

```json
[
  {"line": 4, "base": "व्यवसायाल्मिका", "reading": "व्यवसायात्मिका", "result": "corrected", "why": "not a word"},
  {"line": 7, "base": "गच्छती", "reading": "", "result": "kept", "why": "expected गच्छति", "note": "feminine participle with सा in the next line"}
]
```

- `line`: the number in `text.txt`.
- `base`: the words exactly as the text has them, copied from that line, without the
  line number. They must occur only once in the line, so take in a neighbouring word
  where needed. Two entries must not overlap.
- `reading`: what replaces `base`, in the script of the text. Empty for `kept` and
  `unclear`. To add a line that the text left out, give the line before it as `base`,
  and that line, `\n` and the new line as `reading`.
- `why`: what made you suspect it, in a few words.
- `note`: only when the editor would want to know something more.

Reply with "done", or with what went wrong, for example an image that shows another
page. Do not list your findings.
