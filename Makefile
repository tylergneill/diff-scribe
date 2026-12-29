# diff-scribe
#
#   make run      # open Claude Code with a short welcome: the modes, and what
#                 # to supply for each (.claude/skills/welcome/SKILL.md)
#
#   make refresh-private-skills
#                 # for skills of your own, kept in a clone of another repository in
#                 # private-skills/, one folder each: pull, link each folder into
#                 # .claude/skills/, and have git ignore the links

.PHONY: run refresh-private-skills

run:
	@claude "/welcome"

refresh-private-skills:
	git -C private-skills pull
	@for s in private-skills/*/; do \
	  n=$$(basename "$$s"); \
	  ln -sfn "../../private-skills/$$n" ".claude/skills/$$n"; \
	  grep -qxF "/.claude/skills/$$n" .git/info/exclude || \
	    echo "/.claude/skills/$$n" >> .git/info/exclude; \
	  echo "linked $$n"; \
	done
