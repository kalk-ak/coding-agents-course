# Lesson 5: Skills

Some know-how is long and only needed now and then, like the steps for a release or for adding a new rule.
Put it in a skill, not in `AGENTS.md`. The agent only sees a skill's one-line description until a task
matches it, and then it reads the rest. So skills cost almost nothing until they're used.

![The agent always has AGENTS.md and one line per skill. When you ask for a new flag, the add-vital-rule line matches, so it reads that skill's full SKILL.md.](../figures/skills.svg)

A skill is a folder with a `SKILL.md` file in it:

```markdown
---
name: add-vital-rule
description: Add or change a vital-sign flag or triage rule. Use when asked to add a flag or change a threshold.
---

1. Update docs/SPEC.md first.
2. Write tests for the exact boundary value and one value on each side of it.
3. Change the code until `.venv/bin/python -m pytest -q` passes.
4. Never edit an existing test to make it pass.
```

| Tool        | Put it in                          | Call it by name   |
| ----------- | ---------------------------------- | ----------------- |
| Claude Code | `.claude/skills/add-vital-rule/`   | `/add-vital-rule` |
| Codex       | `.agents/skills/add-vital-rule/`   | `$add-vital-rule` |
| OpenCode    | `.opencode/skills/add-vital-rule/` | `@add-vital-rule` |

OpenCode also reads the other two folders. You rarely need to call a skill by name. Ask for the task, and
the agent picks the skill that matches. So write the description in the words people actually use, and
give exact commands and a way to check the result.

**Try it:** add this skill to the lab and ask for a `severe_hypertension` flag when sbp is 180 or more.
