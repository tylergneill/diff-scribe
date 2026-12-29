#!/usr/bin/env python3
"""Turn a transcription in Clay notation into plain IAST.

  clay_to_iast.py FILE

FILE is a text written by the rules of ../../clay-print/conventions.md, such as
text_data/NAME/transcription.txt. Writes iast.txt beside it, with the same pages, lines,
margin numbers, italics and punctuation; only the notation inside the words changes:

  pār’|ântarita      -> pārāntarita       vowel sandhi, marked in Clay
  Mahā|moha          -> mahāmoha          compound bars; capitals
  ayya|utto          -> ayyaütto          two vowels that stay apart
  bhavat’, ûpasarpa  -> bhavatūpasarpa    sandhi written across punctuation
  pāp’!» îti         -> pāpī!»ti          and across a closing quotation mark

Where a word runs on into the next line, the line ends with a hyphen.
"""

import argparse
import re
import unicodedata
from pathlib import Path

VOWELS = "aāiīuūṛṝḷeoâêîôûōēAĀIĪUŪṚEOÂÊÎÔÛŌĒ"
CIRCUMFLEX = {"âi": "ai", "âu": "au", "Âi": "ai", "Âu": "au",
              "â": "ā", "ê": "e", "î": "ī", "ô": "o", "û": "ū", "ō": "o", "ē": "e",
              "Â": "ā", "Ê": "e", "Î": "ī", "Ô": "o", "Û": "ū", "Ō": "o", "Ē": "e"}
MARKED = r"(âi|âu|Âi|Âu|[âêîôûōēÂÊÎÔÛŌĒ])"  # a vowel that is the result of sandhi

# All that stands between the text of one line and the next: the line break, blank lines,
# a page marker, indentation and a margin number. While the notation is converted it is
# held as \x00 number \x00, so that a word can be followed across it.
BREAK = re.compile(r"[ \t]*\n(?:(?:=== \d+ ===)?[ \t]*\n)*\t*(?:\{[\d.]+\}[ \t]*)?")
HELD = r"\x00\d+\x00"
GAP = rf"((?:[\s|_]|{HELD})*)"  # _ because italics close at the end of a line and open again


def across(gap):
    """What is left of a gap inside a word: italics marks, and a hyphen before a line break."""
    left = "".join(re.findall(rf"{HELD}|_", gap))
    return "-" + left if "\x00" in left else left


def notation(s):
    """Clay notation -> plain IAST, in lower case."""
    vowel = lambda v: CIRCUMFLEX.get(v, v)
    # across a closing quotation mark: X’!» îti -> Xī!»ti
    s = re.sub(rf"[’”]([!?.,]*)([»›]){GAP}(âi|âu|[{VOWELS}])",
               lambda m: vowel(m[4]) + m[1] + m[2] + across(m[3]), s)
    # across other punctuation, which is dropped: bhavat’, ûpasarpāmi
    s = re.sub(rf"[’”][,;:—!?.]+{GAP}{MARKED}", lambda m: across(m[1]) + vowel(m[2]), s)
    # X’ âY, X”|ôY, X’ āY
    s = re.sub(rf"[’”]{GAP}(âi|âu|Âi|Âu|[{VOWELS}])", lambda m: across(m[1]) + vowel(m[2]), s)
    # straight after a compound bar, a space or a line break: tath|âpi
    s = re.sub(rf"\|{MARKED}", lambda m: vowel(m[1]), s)
    s = re.sub(rf"(?<=[\s\x00_]){MARKED}", lambda m: vowel(m[1]), s)
    # two vowels that stay apart: ayya|utto
    s = re.sub(rf"(?<=[{VOWELS}])\|([iu])", lambda m: {"i": "ï", "u": "ü"}[m[1]], s)
    s = re.sub(rf"\|(?=_?{HELD})", "-", s).replace("|", "")
    # what is left of the marks: avagraha, and elision with nothing after it
    s = s.replace("’", "'").replace("”", "")
    return unicodedata.normalize("NFC", s.lower())


def convert(text):
    breaks = []

    def hold(m):
        breaks.append(m[0])
        return f"\x00{len(breaks) - 1}\x00"

    held = BREAK.sub(hold, "\n" + text)  # the added line break lets the first line be like the rest
    return re.sub(r"\x00(\d+)\x00", lambda m: breaks[int(m[1])], notation(held))[1:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    source = ap.parse_args().file
    text = unicodedata.normalize("NFC", source.read_text(encoding="utf-8"))
    result = convert(text)
    target = source.with_name("iast.txt")
    target.write_text(result, encoding="utf-8")
    print(f"wrote {target}")
    for number, line in enumerate(result.split("\n"), 1):
        if re.search(r"[âêîôû]", line):
            print(f"PROBLEM line {number}, a sandhi mark that no rule covers: {line.strip()}")


if __name__ == "__main__":
    main()
