# Lesson 8: Many agents at once

Running several agents means less waiting. Boris Cherny runs "5 Claudes in parallel". The problem is that
agents in one folder share the same files. One agent's half-finished edit breaks another agent's tests,
and `git diff` mixes both jobs together.

![Top: two agents edit the same file in one folder and break each other's tests. Bottom: with worktrees, each agent works on its own branch in its own folder, and both branches merge back into main.](../figures/worktrees.svg)

## One folder per agent (git worktrees)

A worktree is a second copy of your repo, in its own folder, on its own branch:

```bash
git worktree add ../app-feature-a -b feature-a
git worktree add ../app-feature-b -b feature-b
# run one agent in each folder, then go back to the main folder:
git merge feature-a
git merge feature-b
git worktree remove ../app-feature-a
git worktree remove ../app-feature-b
```

The tools can also make one for you: `claude --worktree <name>`, `codex --worktree` and
`opencode run --worktree`. A new worktree doesn't get your ignored files, like `.venv` or `.env`. It also
won't stop two dev servers from fighting over the same port.

## Or one folder, with a rule

Peter Steinberger runs several Codex agents in one folder with one rule: "each agent commits exactly the
files it edited." That works as long as the jobs touch different files.

## Different jobs for different agents

- Writer and reviewer: one agent builds, and a fresh one reviews the result.
- Lead and helpers: the main agent sends side jobs to subagents, and they report back. In OpenCode you can
  call one yourself with `@general` or `@explore`.

The real limit is you. Simon Willison: "I can only focus on reviewing and landing one significant change at
a time." Run only as many agents as you can check.

**Try it:** in the lab, start two agents in two worktrees. Have one add a `bradypnea` flag for resp_rate
below 10, and the other make triage red when resp_rate is above 30. Then merge both branches. A conflict in
the test file is normal: keep both sets of tests.
