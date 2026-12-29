---
name: welcome
description: The short welcome that `make run` opens with. Shows the three modes and what to supply for each.
disable-model-invocation: true
---

# Welcome

Send the message below as it stands, and nothing else. Read no files and run nothing
first. If one of the three modes is missing from your list of skills, add
"(not built yet)" after its name.

When the user answers, start with the `prepare` skill, then the skill for their mode.

---

**Welcome to diff-scribe.** What you supply decides what I do:

1. **Transcribe:** give me page images, and I type out every page.
2. **Proofread:** give me page images and a text of them, and I read the text and check the page wherever something looks off.
3. **Reconcile:** give me page images and two texts of them, one to improve and one to compare it with, and I check the page wherever the two disagree.

Page images can be a PDF or a folder of pictures. The more text you supply, the fewer tokens it takes.

Which files do you have, and where are they?
