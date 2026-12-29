# diff-scribe
#
#   make run      # open Claude Code with a short welcome: the modes, and what
#                 # to supply for each (.claude/skills/welcome/SKILL.md)

.PHONY: run

run:
	@claude "/welcome"
