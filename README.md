# diff-scribe

A Sanskrit-focused framework for using Claude to improve digital texts.

It continues [sane-diff](https://github.com/tylergneill/sane-diff) and
claude-sanskrit-scribe in one tool. **v0 is being designed: this README
describes the plan, and nothing here runs yet.**

## Three jobs

What you hand over decides the job. Every job starts from page images; each
further text means less for Claude to read closely.

| | image | base | suggester | job | Claude's attention |
|---|---|---|---|---|---|
| 1 | ✓ | | | full-page transcription | the whole page (most tokens) |
| 2 | ✓ | ✓ | | selective proofreading | the whole page, but writes only its corrections |
| 3 | ✓ | ✓ | ✓ | diff reconciliation | only where the two texts disagree (fewest tokens) |

- The **image** is the source: a scanned edition, a manuscript, or pages
  captured from an online reader.
- The **base** is the text being improved.
- The **suggester** is a second, independent text of the same pages, such as
  an OCR.

The jobs can follow one another. A transcription from job 1 can be the base
or the suggester of job 3. Job 3 cannot see an error that both of its texts
share, and job 2 can.

## Using it

Open Claude Code in this repository and say what you have and what you want.
There are no make targets to learn and no config files to edit.

- **One skill per job** holds the instructions for that job.
- **Source add-ons** hold what is particular to a kind of source: printed
  Devanagari, manuscripts, the Clay Sanskrit Library. Some are specific to
  Sanskrit and some are not.
- **Scripts** do only the mechanical parts, such as extracting page images,
  finding the differences between two texts, and applying decisions. Claude
  runs them for you.
