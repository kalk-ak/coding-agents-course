# Lesson 6: Check the work

"All tests pass!" can be true while the code is still wrong. The most useful habit is to give the agent
something it can run that says pass or fail, and then check its work yourself. Boris Cherny says that alone
can "2-3x the quality of the final result".

- Read `git diff` after every task. Look for changed or deleted tests, hard-coded answers, and files you
  didn't expect.
- Write tests from the spec, not from the code. Tests written by reading buggy code learn the bug.
- Run the real thing: the script on real data, or the page in a browser.
- Get a second opinion from a fresh session that didn't write the code. Codex has `/review` built in.
- Watch for cheating. Kent Beck looks for "any indication that the genie was cheating, for example by
  disabling or deleting tests."

You can make a check automatic with a hook. This one goes in `.claude/settings.json`, and it won't let
Claude Code finish while the tests fail:

```json
{"hooks": {"Stop": [{"hooks": [{"type": "command",
  "command": "cd \"$CLAUDE_PROJECT_DIR\" && .venv/bin/python -m pytest -q 1>&2 || exit 2"}]}]}}
```

![The agent says it's done. The Stop hook runs the tests. If they fail, exit code 2 sends the agent back to work. When they pass, it's done.](../figures/stop-hook.svg)

Codex has hooks too, and OpenCode uses plugins for the same job.

**Try it:** the lab has two bugs that no test catches. Ask the agent to write a test for every boundary
value in `docs/SPEC.md`, without fixing anything yet. Two of the new tests should fail. Then let it fix
the code.
