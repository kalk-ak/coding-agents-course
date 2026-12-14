# Working with coding agents

A short course on using AI coding agents well: Claude Code, Codex and OpenCode. Eight quick lessons, about
15 minutes of reading in all.

**Read it online: [coding-agents-course.vercel.app](https://coding-agents-course.vercel.app)**

A coding agent is an AI that works inside your project. It reads your files, changes them, runs your tests,
and keeps going until the job is done. These lessons cover the habits that make that work.

![A chatbot answers and you do the work. A coding agent does the work and you check it.](figures/chatbot-vs-agent.svg)

## Lessons

1. [What a coding agent is](lessons/01_what_is_a_coding_agent.md)
2. [Install and connect](lessons/02_setup_and_connecting.md)
3. [Working with an agent](lessons/03_working_with_an_agent.md)
4. [Set up your folder](lessons/04_your_project_folder.md)
5. [Skills](lessons/05_skills.md)
6. [Check the work](lessons/06_checking_the_work.md)
7. [Loops](lessons/07_loops.md)
8. [Many agents at once](lessons/08_many_agents.md)

Keep the [cheat sheet](lessons/cheat_sheet.md) open while you work. The [sources](lessons/sources.md) page
links to everything quoted.

## Practice

Lessons 2 to 8 each end with one optional thing to try in a small practice project. It lives in its own
repo, [coding-agents-lab](https://github.com/kalk-ak/coding-agents-lab), and
[the practice page](lessons/practice.md) shows how to set it up.

## A note on the tools

Everything here was checked against Claude Code 2.1, Codex CLI 0.176 and OpenCode 2.5 in December 2026.
These tools change fast. If a command doesn't work, run the tool's `--help` or ask the agent.

## How the site is built

The lessons are plain Markdown. `python3 site/figures.py` draws the animated figures in `figures/`, and
`python3 site/build.py` turns everything into one page, `public/index.html` (it needs
[pandoc](https://pandoc.org)). `python3 site/card.py` draws `public/og.png`, the picture that shows up
when someone shares the link (it needs chromium). Vercel serves the `public/` folder.
