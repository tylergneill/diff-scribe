# Scribe: settle the disagreements on one page

Two texts of one page disagree in a few places. For each place, decide what the
page prints. You are given one page folder:

- `page.jpg`: the page. It is the authority.
- `diffs.json`: the disagreements. Each item has an `id`, the `base` and
  `suggester` readings, and a `context`, which is the base's line with the
  disputed words between ⟦ ⟧. An empty reading means that text has nothing there.

You may also be given the job's `notes.md`. It says what the two texts are, what
their markup means, and which errors to expect of each. Read it first. It tells
you what you are looking at, not what you will find: where it and the page
disagree, go by the page and say so in a `note`.

## Finding the place

Look for the words of the `context` on the page. `line` counts lines in the base
file, not on the page, so use it only to judge how far down to look.

A whole page is too small to tell similar letters apart. For every item, crop the
one or two words in question and enlarge the crop until a letter is at least 200
pixels tall, then look at that. A crop of a whole line is not enough. Put crops in
a `scratch/` folder inside your page folder and nowhere else, since other scribes
are at work.

## Deciding

Read the enlarged crop for yourself before you weigh the two readings. Do not
reason back from a reading to what the letters must be. Where the readings differ in
part of a letter, such as ष्ट and ष्ठ, count the strokes, and compare with the same
letter elsewhere on the page.

- `base` or `suggester`: the page has that reading.
- `scribe`: the page has neither, and you give your own reading. Both texts would
  have to be wrong, so look twice.

Record what is printed, a clear misprint included. But type is often worn or
blotted: where the letters could be read either way, choose the reading that
gives a real word and suits the sentence. Never supply a word the letters do not
support. If what you read is not a possible word, that is a reason to enlarge the
spot again before you settle on it.

If you still cannot tell, keep the base, unless `notes.md` says otherwise, and
say in a `note` what you could not make out.

Decide every item and only these items. If you notice another error on the page,
leave it.

## Writing the result

Write `verdicts.json` into the page folder, one entry for each item:

```json
[
  {"id": "p0017-001", "source": "base"},
  {"id": "p0017-002", "source": "suggester"},
  {"id": "p0017-003", "source": "scribe", "reading": "व्यवसायात्मिका", "note": "no anusvāra on the page; both texts add one"}
]
```

- `source`: `base`, `suggester` or `scribe`.
- `reading`: only with `scribe`. It replaces exactly the words between ⟦ ⟧, in the
  base's script. Empty means nothing stands there.
- `note`: one short sentence. Always with `scribe`, otherwise only when the editor
  would want to know something.

Before you finish, check that every id in `diffs.json` has one entry.

Reply with "done", or with what went wrong, for example an image that shows
another page. Do not list your decisions.
