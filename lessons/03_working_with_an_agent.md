# Lesson 3: Working with an agent

Most bad results come from vague requests. Say what you want, where the truth is, and how you'll know it's
done.

> Weak: fix the bug
>
> Better: `test_mean_arterial_pressure` fails. The formula is in section 2 of @docs/SPEC.md. Fix the code,
> not the test, then run the tests and show me the output.

Here's what that better request looks like when the agent runs it:

![A terminal session: the agent reads the spec and code, runs the tests (1 failed), edits one line, runs the tests again (11 passed) and reports back.](../figures/terminal.svg)

## The rhythm

1. Look. Have it read the relevant files and explain them, with no changes.
2. Plan. For anything bigger than a small fix, ask for a plan first. Plan mode is `/plan` or Shift+Tab in
   Claude Code and Codex. In OpenCode, Shift+Tab switches to the Plan agent.
3. Do.
4. Check. Run the tests and read `git diff`. Don't trust "All done!".
5. Commit. Small commits make undo easy.

![Five steps: look, plan, do, check, commit. If the check fails, go back to do.](../figures/rhythm.svg)

## Small habits

- Type `@` to pull in a file by name instead of describing it.
- Start a fresh chat for each new task: `/clear` in Claude Code, `/new` in Codex and OpenCode. Long chats
  get sloppy. `/compact` shrinks one.
- If it drifts, press Esc. After two failed corrections, start over with a better prompt.

![One long chat fills the agent's memory with old tasks and logs. A fresh chat per task leaves room to think.](../figures/context-window.svg)

**Try it:** in the lab, ask "Make the tests pass", then run `git diff` to see whether it fixed the code or
just changed the test.
