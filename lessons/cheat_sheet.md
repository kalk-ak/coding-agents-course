# Cheat sheet

| What you want         | Claude Code                   | Codex                | OpenCode                  |
| --------------------- | ----------------------------- | -------------------- | ------------------------- |
| Start                 | `claude`                      | `codex`              | `opencode`                |
| Plan first            | `/plan` or Shift+Tab          | `/plan` or Shift+Tab | Shift+Tab (Plan agent)    |
| Pull in a file        | `@path/to/file`               | `@path/to/file`      | `@path/to/file`           |
| Fresh chat            | `/clear`                      | `/new`               | `/new`                    |
| Shrink a long chat    | `/compact`                    | `/compact`           | `/compact`                |
| Undo the last change  | `/rewind` or Esc Esc          | git                  | `/undo`                   |
| Rules file            | `CLAUDE.md` with `@AGENTS.md` | `AGENTS.md`          | `AGENTS.md`               |
| Draft the rules file  | `/init`                       | `/init`              | `/init`                   |
| Skills folder         | `.claude/skills/`             | `.agents/skills/`    | `.opencode/skills/`       |
| Add an MCP server     | `claude mcp add`              | `codex mcp add`      | `opencode mcp add`        |
| One task, then exit   | `claude -p "..."`             | `codex exec "..."`   | `opencode run "..."`      |
| Work in a worktree    | `claude --worktree <name>`    | `codex --worktree`   | `opencode run --worktree` |
| Get a review          | a fresh session               | `/review`            | a fresh session           |

Git works the same everywhere:

```bash
git diff                                 # what changed
git restore .                            # throw away uncommitted changes
git add -A && git commit -m "message"    # save a checkpoint
git worktree add ../copy -b my-branch    # a second folder on its own branch
```
