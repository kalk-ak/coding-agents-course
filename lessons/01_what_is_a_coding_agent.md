# Lesson 1: What a coding agent is

A chatbot answers questions. A coding agent does the work. It runs in your terminal, inside your project.
It reads your files, changes them, runs your tests, looks at the result, and tries again until the job is
done.

![A chatbot answers and you do the work. A coding agent reads files, runs tests, edits and repeats until the tests pass, then tells you what it changed.](../figures/chatbot-vs-agent.svg)

Simon Willison sums it up in one line: "An LLM agent runs tools in a loop to achieve a goal."

## Why it matters

They got good very quickly. METR, a research group, measures how long a task (in human time) an AI can
finish about half the time. That was about an hour in early 2025. By late 2026 it was roughly 40 hours,
though that estimate is very uncertain.

![Line chart on a log scale: about 1 hour in March 2025, 2 hours 17 minutes in August 2025, about 40 hours in November 2026, with an error range of 13 to over 2,600 hours.](../figures/time-horizon.svg)

In Stack Overflow's 2026 survey, 73% of developers said they use AI coding tools every day, and Google
said about 75% of its new code is written by AI and approved by engineers.

Your job shifts from typing code to deciding what to build and checking that it was built right. As Andrej
Karpathy put it: "Don't tell it what to do, give it success criteria and watch it go."

## The catch

Agents are confident and sometimes wrong. In a 2025 study, experienced developers were 19% slower with AI
tools while believing they were faster.

![Bar chart: developers felt about 20% faster with AI tools but were measured 19% slower.](../figures/felt-vs-measured.svg)

AI-written code still fails security checks often. The rest of this course is the habits that fix this:
clear requests, a well-set-up folder, and checking the work.
