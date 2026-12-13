# Lesson 2: Install and connect

Here's what you're setting up: the agent runs on your computer, talks to an AI model, and can reach outside
services.

![You ask the agent on your computer. It works with your files and the terminal, talks to the AI model through a subscription or an API key, and reaches outside services like GitHub through MCP.](../figures/connections.svg)

## Install one

```bash
# Claude Code
curl -fsSL https://claude.ai/install.sh | bash

# Codex
npm install -g @openai/codex

# OpenCode
curl -fsSL https://opencode.ai/v2/install | bash
```

These work on Mac, Linux, and Windows inside WSL.

## Log in

You can pay with a subscription (Claude Pro or Max, ChatGPT Plus or Pro) and log in through your browser,
or with an API key, which bills per use.

- Claude Code: run `claude` and log in, or set `ANTHROPIC_API_KEY`. If that key is set, it's used instead
  of your subscription. `/status` shows which one is active.
- Codex: `codex login`, or `printenv OPENAI_API_KEY | codex login --with-api-key`.
- OpenCode: `/connect` inside the app, or `opencode auth login`. It works with over 200 providers,
  including models on your own computer.

Keep keys out of chats and out of git. Put them in a `.env` file that's listed in `.gitignore`. If a key
leaks, revoke it straight away.

## Connect other tools (MCP)

MCP lets the agent use outside services such as GitHub, a database, or a browser:

```bash
claude mcp add --transport http <name> <url>
codex mcp add <name> --url <url>
opencode mcp add <name> --url <url>
```

Only add what you use. If a service has a command-line tool, like `gh` for GitHub, the agent can usually
just use that.

## APIs in your code

Agents write API code from memory, and that memory goes stale. Give them the docs link or an example
response.

**Try it:** install one agent, start it in [the lab](practice.md), and ask "What does this project do?
Don't change anything."
