# The practice project

Lessons 2 to 8 each end with one optional thing to try in a small practice project. It's a toy triage
toolkit: it reads a patient's vital signs, flags the worrying ones, and gives a colour. It lives in
[its own repo](https://github.com/kalk-ak/coding-agents-lab), so the agent you practise with sees only the
project, not this course.

```bash
git clone https://github.com/kalk-ak/coding-agents-lab.git clinic-lab
cd clinic-lab
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest -q
```

You should see `1 failed, 10 passed`. That's on purpose: Lesson 3 fixes it.
