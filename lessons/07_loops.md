# Lesson 7: Loops

A loop runs the agent again and again over a list of small tasks while you do something else. The best
known version is Geoffrey Huntley's "Ralph" loop:

```bash
while :; do cat PROMPT.md | claude ; done
```

Each round starts with a fresh memory, so whatever needs remembering lives in files: the task list, a
progress file, and git. Every tool has a "do one task, then exit" mode for loops: `claude -p "..."`,
`codex exec "..."` and `opencode run "..."`.

![Five rounds of a loop. Each round a fresh agent does one to-do item and the script commits only if the tests pass. Round 3 fails, so round 4 tries that item again.](../figures/ralph-loop.svg)

A good loop has four things:

1. One small task per round, such as "do the first unchecked item in TODO.md".
2. A check that the loop runs itself, like the tests, instead of trusting the agent's "done".
3. A way to stop: the list is finished, a round limit is hit, or the same thing keeps failing. In Claude
   Code, `--max-turns` and `--max-budget-usd` put a cap on each run.
4. A safe place to run: a branch or a container, no real passwords, and no pushing.

Some of this is built in. Claude Code has `/loop 5m <prompt>` to repeat on a timer, and `/goal <condition>`
to keep working until a condition is met. Codex has `/goal` too.

Afterwards, read the progress notes and the git log, not just "Done". A ticked box only means an agent
said it finished.

**Try it:** in the lab, run `scripts/loop.sh claude 5` (or use `codex` or `opencode`). Each round, a fresh
agent does one item from `docs/TODO.md`. Then the script runs the tests and commits only if they pass.
