# Lesson 4: Set up your folder

Every session starts from zero, because the agent doesn't remember yesterday. So give it a short file it
reads every time: `AGENTS.md` in the project root. Codex, OpenCode and recent versions of Claude Code all
read it. For Claude Code, also add a `CLAUDE.md` that holds one line, `@AGENTS.md`.

Keep it short. Put in what the agent can't work out on its own: what the project is, the exact commands,
the rules, and anything it must never do.

```markdown
# Clinic toolkit
Python toolkit that turns vital signs into triage flags. Teaching code, not for clinical use.

## Commands
- Test: `.venv/bin/python -m pytest -q` (run it before saying you're done)

## Rules
- docs/SPEC.md is the source of truth. If the code and the spec disagree, the code is wrong.
- Never edit an existing test to make it pass.
- No new dependencies without asking.
```

When the agent makes a mistake that one sentence would have prevented, add that sentence. Commit the file
so everyone shares it.

## A layout that works

```
AGENTS.md          rules and commands
CLAUDE.md          one line: @AGENTS.md
docs/SPEC.md       what the software should do
docs/PLAN.md       the plan for the current change
docs/PROGRESS.md   notes for the next session
.agents/skills/    reusable routines (Lesson 5)
```

The chat is wiped between sessions, so anything worth remembering goes in a file.

![Codex and OpenCode read AGENTS.md, and Claude Code reaches it through CLAUDE.md. AGENTS.md is short and points to longer docs that the agent reads only when needed.](../figures/agents-md.svg)

## How experienced developers do it

- Mitchell Hashimoto (Ghostty) keeps a root `AGENTS.md` of about 40 lines, plus smaller ones in
  subfolders. "Each line in that file is based on a bad agent behavior."
- Peter Steinberger cut his from about 800 lines to 120. The details live in `docs/*.md`, and each doc says
  when to read it.
- OpenAI's team keeps theirs to about 100 lines, as "the table of contents" for a `docs/` folder.
- Harper Reed writes `spec.md`, then `prompt_plan.md` and `todo.md`, and the agent works through the to-do
  list.
- Boris Cherny, who created Claude Code, says his team shares one `CLAUDE.md` in git and adds to it whenever
  Claude gets something wrong.

![Bar chart of rules-file length: Steinberger about 800 lines before and 120 after, OpenAI's team about 100, Hashimoto about 40, with Anthropic's advice to stay under 200.](../figures/agents-md-sizes.svg)

The pattern: a short rules file that points to longer docs, plans written down before coding, and exact
file paths instead of vague descriptions.

**Try it:** run `/init` in the lab, then cut what it writes down to about the size of the example above.
