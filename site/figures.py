#!/usr/bin/env python3
"""Draw the course figures: animated SVG files in figures/.

Each file works on its own (GitHub shows it as an image) and inline in the web page,
where site/build.py starts each animation when it scrolls into view. When the reader
asks for reduced motion, every figure shows a complete still picture instead.

Run it again after changing a figure:   python3 site/figures.py
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"

FONT = "'Hanken Grotesk',system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
INK, MUTED, SKY, PINK, MINT = "#eef5fb", "#a8c0d6", "#8fd3ff", "#ff5c8a", "#5fe0a8"
CARD, SEA, NODE, RAISED, LINE = "#061b30", "#0a2540", "#0f3152", "#14406a", "rgba(143,211,255,.22)"
DATA_SKY, DATA_PINK, NEUTRAL = "#3d9df0", "#f0507e", "#8597ab"  # chart marks, checked for contrast and colour blindness


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def pct(value):
    return f"{max(0.0, min(100.0, value)):.2f}%"


class Figure:
    def __init__(self, name, prefix, width, height, title, desc, cycle=10):
        self.name, self.p, self.w, self.h = name, prefix, width, height
        self.title, self.desc, self.cycle = title, desc, cycle
        self.body, self.css, self.defs, self.count = [], [], [], 0

    # ---- animation classes -------------------------------------------------------------
    def keyframes(self, frames, duration=None, repeat="infinite", delay=0.0, timing="ease-in-out", extra=""):
        self.count += 1
        name = f"{self.p}{self.count}"
        self.css.append(f"@keyframes {name}{{{frames}}}")
        self.css.append(f".{name}{{animation:{name} {duration or self.cycle}s {timing} {delay}s {repeat} both;{extra}}}")
        return name

    def appear(self, start, end=94, dy=6):
        """Hidden until start% of the loop, shown until end%, hidden again for the restart."""
        return self.keyframes(f"0%,{pct(start)}{{opacity:0;transform:translateY({dy}px)}}"
                              f"{pct(start + 4)},{pct(end)}{{opacity:1;transform:none}}"
                              f"{pct(end + 4)},100%{{opacity:0;transform:none}}")

    def grow(self, start, origin="left center", end=94):
        """Grows out of one edge at start% of the loop."""
        axis = "scaleY(0)" if origin.startswith(("top", "bottom")) else "scaleX(0)"
        return self.keyframes(f"0%,{pct(start)}{{opacity:0;transform:{axis}}}"
                              f"{pct(start + 5)},{pct(end)}{{opacity:1;transform:none}}"
                              f"{pct(end + 4)},100%{{opacity:0;transform:none}}",
                              extra=f"transform-box:fill-box;transform-origin:{origin}")

    def pop(self, start, end=94):
        return self.keyframes(f"0%,{pct(start)}{{opacity:0;transform:scale(.2)}}"
                              f"{pct(start + 3)},{pct(end)}{{opacity:1;transform:none}}"
                              f"{pct(end + 4)},100%{{opacity:0;transform:none}}",
                              extra="transform-box:fill-box;transform-origin:center")

    def draw(self, start, finish, end=94):
        """For a path with pathLength="1": draws itself from start% to finish% of the loop."""
        return self.keyframes(f"0%,{pct(start)}{{stroke-dashoffset:1}}"
                              f"{pct(finish)},{pct(end)}{{stroke-dashoffset:0;opacity:1}}"
                              f"{pct(end + 4)},100%{{stroke-dashoffset:0;opacity:0}}",
                              timing="ease-out", extra="stroke-dasharray:1")

    def windows(self, spans, still=False):
        """Shown only during the given (start%, end%) spans. When motion is off it shows only if `still`."""
        points = [(0.0, 0 if spans[0][0] > 0 else 1)]
        for start, end in spans:
            points += [(start - 0.8, 0), (start, 1), (end, 1), (end + 0.8, 0)]
        points.append((100.0, 1 if spans[-1][1] >= 100 else 0))
        at = {}
        for when, value in points:
            at[round(max(0.0, min(100.0, when)), 2)] = value
        frames = "".join(f"{when:.2f}%{{opacity:{value}}}" for when, value in sorted(at.items()))
        return self.keyframes(frames, timing="linear", extra=f"opacity:{1 if still else 0}")

    def timeline(self, points, timing="linear", extra=""):
        """points: (seconds, css) pairs within one loop."""
        frames = "".join(f"{pct(when / self.cycle * 100)}{{{css}}}" for when, css in sorted(points))
        return self.keyframes(frames, timing=timing, extra=extra)

    def once(self, frames, duration, delay=0.0, extra=""):
        return self.keyframes(frames, duration=duration, repeat="1", delay=delay, timing="ease-out", extra=extra)

    def flow(self):
        """Marching dashes along a line, to show which way things move."""
        if not any(rule.startswith(f".{self.p}-flow") for rule in self.css):
            self.css.append(f"@keyframes {self.p}-flow{{to{{stroke-dashoffset:-28}}}}")
            self.css.append(f".{self.p}-flow{{stroke-dasharray:7 7;animation:{self.p}-flow 1.4s linear infinite}}")
        return f"{self.p}-flow"

    def marker(self, color):
        marker_id = f"{self.p}-tip-{color.strip('#')}"
        tag = (f'<marker id="{marker_id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" '
               f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{color}"/></marker>')
        if tag not in self.defs:
            self.defs.append(tag)
        return f"url(#{marker_id})"

    # ---- shapes ------------------------------------------------------------------------
    def text(self, x, y, content, size=None, fill=None, weight=None, anchor=None, mono=False, cls=None, raw=False):
        attrs = [f'x="{x}"', f'y="{y}"']
        if size:
            attrs.append(f'font-size="{size}"')
        if fill:
            attrs.append(f'fill="{fill}"')
        if weight:
            attrs.append(f'font-weight="{weight}"')
        if anchor:
            attrs.append(f'text-anchor="{anchor}"')
        classes = " ".join(c for c in (f"{self.p}-mono" if mono else "", cls or "") if c)
        if classes:
            attrs.append(f'class="{classes}"')
        return f'<text {" ".join(attrs)}>{content if raw else esc(content)}</text>'

    def rect(self, x, y, w, h, rx=12, fill=NODE, stroke=SKY, sw=1.5, cls=None, extra=""):
        stroke_attrs = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        cls_attr = f' class="{cls}"' if cls else ""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{stroke_attrs}{cls_attr}{extra}/>'

    def path(self, d, stroke=SKY, sw=2, fill="none", cls=None, end=None, start=None, extra=""):
        cls_attr = f' class="{cls}"' if cls else ""
        markers = (f' marker-end="{self.marker(end)}"' if end else "") + \
                  (f' marker-start="{self.marker(start)}"' if start else "")
        return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"'
                f'{markers}{cls_attr}{extra}/>')

    def circle(self, cx, cy, r, fill=NODE, stroke=None, sw=1.5, cls=None, extra=""):
        stroke_attrs = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        cls_attr = f' class="{cls}"' if cls else ""
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{stroke_attrs}{cls_attr}{extra}/>'

    def g(self, cls, *children, extra=""):
        cls_attr = f' class="{cls}"' if cls else ""
        return f"<g{cls_attr}{extra}>" + "".join(children) + "</g>"

    def add(self, *parts):
        self.body.extend(parts)

    def svg(self):
        css = "\n".join([f".{self.p}-mono{{font-family:{MONO}}}", *self.css,
                         f"@media (prefers-reduced-motion:reduce){{.fig-{self.p} *{{animation:none!important}}}}"])
        defs = f"<defs>{''.join(self.defs)}</defs>\n" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" class="fig-{self.p}" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="{self.p}-title {self.p}-desc" '
                f'font-family="{FONT}" font-size="15" fill="{INK}">\n'
                f'<title id="{self.p}-title">{esc(self.title)}</title>\n'
                f'<desc id="{self.p}-desc">{esc(self.desc)}</desc>\n'
                f"<style>\n{css}\n</style>\n{defs}"
                f'<rect x="0.75" y="0.75" width="{self.w - 1.5}" height="{self.h - 1.5}" rx="16" fill="{CARD}" '
                f'stroke="{LINE}" stroke-width="1.5"/>\n' + "\n".join(self.body) + "\n</svg>\n")

    def save(self):
        (OUT / f"{self.name}.svg").write_text(self.svg())


def bullet(content):
    return f'<tspan fill="{SKY}">●</tspan> {content}'


# ---- Lesson 1 ------------------------------------------------------------------------------

def chatbot_vs_agent():
    f = Figure("chatbot-vs-agent", "cv", 760, 320, "A chatbot compared with a coding agent",
               "Left: you ask a chatbot why a test fails. It suggests some code, and you copy, paste and run it "
               "yourself. Right: a coding agent reads the files, runs the tests, sees one failure, edits the code, "
               "runs the tests again until they pass, and then tells you what it changed.")
    f.add(f.rect(24, 24, 344, 272, rx=14, fill=SEA, stroke=LINE),
          f.rect(392, 24, 344, 272, rx=14, fill=SEA, stroke=LINE),
          f.text(44, 58, "A chatbot", 18, SKY, 600),
          f.text(412, 58, "A coding agent", 18, SKY, 600))
    f.add(f.g(f.appear(3), f.rect(150, 76, 198, 38, rx=16, fill=RAISED, stroke=None),
              f.text(166, 100, "My test fails. Why?")),
          f.g(f.appear(13), f.rect(40, 126, 252, 64, rx=16, fill=NODE, stroke=LINE),
              f.text(56, 151, "Maybe line 12. Try this:"),
              f.text(56, 175, "line_12 = new_code()", 13, MUTED, mono=True)),
          f.g(f.appear(25), f.text(44, 222, "Then you copy it, paste it,", fill=MUTED),
              f.text(44, 244, "run it, and come back.", fill=MUTED)),
          f.g(f.appear(35), f.text(44, 278, "It answers. You do the work.", weight=600)))
    rows = [(6, 98, bullet("read SPEC.md and vitals.py")),
            (16, 126, bullet(f'ran the tests: <tspan fill="{PINK}">1 failed</tspan>')),
            (27, 154, bullet("edited vitals.py")),
            (38, 182, bullet(f'ran the tests: <tspan fill="{MINT}">all pass</tspan>')),
            (49, 210, bullet("told you what it changed"))]
    for start, y, content in rows:
        f.add(f.g(f.appear(start), f.text(412, y, content, 13, mono=True, raw=True)))
    f.add(f.g(f.appear(31), f.path("M 622 176 C 652 176, 652 121, 622 121", stroke=SKY, sw=1.8, end=SKY),
              f.text(664, 138, "repeats", 12, MUTED), f.text(664, 153, "until it", 12, MUTED),
              f.text(664, 168, "passes", 12, MUTED)),
          f.g(f.appear(58), f.text(412, 278, "It does the work. You check it.", weight=600)))
    f.save()


def time_horizon():
    f = Figure("time-horizon", "th", 760, 340, "How long a task AI can finish, half the time",
               "Line chart on a log scale, measured by METR in hours of human work. About 1 hour in March 2025, "
               "2 hours 17 minutes in August 2025, and about 40 hours in November 2026, with a very wide error "
               "range of 13 hours to over 2,600 hours. It has been doubling roughly every 3.6 months.")

    def x_of(month):  # months after the start of January 2025
        return round(96 + month * (620 / 24), 1)

    def y_of(hours):
        import math
        return round(296 - (math.log10(hours) + math.log10(2)) * (200 / math.log10(400)), 1)

    f.add(f.text(32, 44, "How long a task AI can finish, half the time", 18, INK, 600),
          f.text(32, 67, "Measured by METR in hours of human work. Log scale.", 14, MUTED))
    for hours, label in ((1, "1 h"), (10, "10 h"), (100, "100 h")):
        f.add(f.path(f"M 96 {y_of(hours)} L 716 {y_of(hours)}", stroke="rgba(143,211,255,.14)", sw=1),
              f.text(86, y_of(hours) + 4, label, 12.5, MUTED, anchor="end"))
    f.add(f.path("M 96 296 L 716 296", stroke="rgba(143,211,255,.35)", sw=1),
          f.text(96, 318, "Jan 2025", 12.5, MUTED), f.text(x_of(12), 318, "Jan 2026", 12.5, MUTED, anchor="middle"),
          f.text(716, 318, "Dec 2026", 12.5, MUTED, anchor="end"))
    p1, p2, p3 = (x_of(2.6), y_of(1)), (x_of(7.2), y_of(2.283)), (x_of(22.65), y_of(40))
    f.add(f.path(f"M {p1[0]} {p1[1]} L {p2[0]} {p2[1]} L {p3[0]} {p3[1]}", stroke=DATA_SKY, sw=2,
                 cls=f.once("from{stroke-dashoffset:1}to{stroke-dashoffset:0}", 2.0, 0.3, "stroke-dasharray:1"),
                 extra=' pathLength="1"'))
    f.add(f.g(f.once("from{opacity:0;transform:scaleY(0)}to{opacity:1;transform:none}", 0.8, 2.3,
                     "transform-box:fill-box;transform-origin:bottom center"),
              f.path(f"M {p3[0]} {y_of(13)} L {p3[0]} 100", stroke=DATA_SKY, sw=2, end=DATA_SKY,
                     extra=' stroke-opacity=".7"'),
              f.path(f"M {p3[0] - 7} {y_of(13)} L {p3[0] + 7} {y_of(13)}", stroke=DATA_SKY, sw=2,
                     extra=' stroke-opacity=".7"')),
          f.g(f.once("from{opacity:0}to{opacity:1}", 0.8, 2.6),
              f.text(716, 89, "error range: 13 h to over 2,600 h", 12.5, MUTED, anchor="end"),
              f.text(716, 282, "doubling roughly every 3.6 months", 12.5, MUTED, anchor="end")))
    labels = [(p1, 0.25, "March 2025: about 1 hour", f.text(p1[0], p1[1] - 16, "about 1 h", 14, INK, 600, "middle")),
              (p2, 0.9, "August 2025: 2 hours 17 minutes",
               f.text(p2[0] - 10, p2[1] - 12, "2 h 17 min", 14, INK, 600, "end")),
              (p3, 2.2, "November 2026: about 40 hours (13 h to over 2,600 h)",
               f.text(p3[0] - 14, p3[1] - 14, "about 40 h", 14, INK, 600, "end"))]
    for (cx, cy), delay, tip, label in labels:
        f.add(f.g(f.once("from{opacity:0;transform:scale(.3)}to{opacity:1;transform:none}", 0.5, delay,
                         "transform-box:fill-box;transform-origin:center"),
                  f"<title>{esc(tip)}</title>", f.circle(cx, cy, 12, fill="transparent"),
                  f.circle(cx, cy, 5.5, fill=DATA_SKY, stroke=CARD, sw=2.5)),
              f.g(f.once("from{opacity:0}to{opacity:1}", 0.6, delay + 0.2), label))
    f.save()


def felt_vs_measured():
    f = Figure("felt-vs-measured", "fm", 760, 232, "Felt faster, measured slower",
               "Bar chart from METR's 2025 study of experienced developers using AI tools. They felt about 20% "
               "faster, but were measured as 19% slower.")
    zero, scale = 460, 8
    f.add(f.text(32, 44, "Felt faster, measured slower", 18, INK, 600),
          f.text(32, 67, "METR's 2025 study of experienced developers using AI tools", 14, MUTED),
          f.text(32, 119, "How fast it felt"), f.text(32, 165, "What was measured"))
    f.add(f.g(f.once("from{transform:scaleX(0)}to{transform:none}", 1.0, 0.3,
                     "transform-box:fill-box;transform-origin:left center"),
              "<title>Felt about 20% faster</title>",
              f.rect(zero, 100, 20 * scale, 28, rx=4, fill=DATA_SKY, stroke=None)),
          f.g(f.once("from{transform:scaleX(0)}to{transform:none}", 1.0, 0.9,
                     "transform-box:fill-box;transform-origin:right center"),
              "<title>Measured 19% slower</title>",
              f.rect(zero - 19 * scale, 146, 19 * scale, 28, rx=4, fill=DATA_PINK, stroke=None)),
          f.g(f.once("from{opacity:0}to{opacity:1}", 0.6, 1.2),
              f.text(zero + 20 * scale + 10, 119, "20% faster", weight=600)),
          f.g(f.once("from{opacity:0}to{opacity:1}", 0.6, 1.8),
              f.text(zero - 19 * scale - 10, 165, "19% slower", weight=600, anchor="end")),
          f.path(f"M {zero} 90 L {zero} 184", stroke=NEUTRAL, sw=1.5),
          f.text(zero - 8, 206, "← slower", 12.5, MUTED, anchor="end"),
          f.text(zero + 8, 206, "faster →", 12.5, MUTED))
    f.save()


# ---- Lesson 2 ------------------------------------------------------------------------------

def connections():
    f = Figure("connections", "cn", 760, 360, "How the pieces connect",
               "You ask the agent, which runs on your computer. It reads and changes your files and runs tests and "
               "git in the terminal. It talks to the AI model, which you pay for with a subscription or an API key, "
               "and it can use outside services such as GitHub, a database or a browser through MCP.")
    flow = f.flow()
    f.add(f.rect(24, 36, 482, 300, rx=16, fill="none", stroke=LINE, extra=' stroke-dasharray="5 6"'),
          f.text(44, 62, "On your computer", 13, MUTED))
    f.add(f.circle(78, 196, 30, fill=NODE, stroke=SKY), f.circle(78, 186, 7, fill=SKY),
          f.path("M 64 211 C 64 198, 92 198, 92 211 Z", stroke="none", fill=SKY),
          f.text(78, 248, "You", weight=600, anchor="middle"))
    paths = ["M 110 196 L 134 196", "M 300 159 C 300 118, 330 97, 360 97", "M 300 235 C 300 276, 330 297, 360 297",
             "M 338 186 C 440 186, 450 150, 524 150", "M 338 210 C 430 210, 450 250, 524 250"]
    for i, d in enumerate(paths):
        f.add(f.path(d, stroke=SKY, sw=2, cls=flow, end=SKY, start=SKY if i in (1, 2) else None,
                     extra=' stroke-opacity=".85"'))
    halo = f.keyframes("0%,100%{opacity:0}50%{opacity:.7}", duration=2.6)
    f.add(f.rect(132, 153, 212, 88, rx=18, fill="none", stroke=SKY, sw=2, cls=halo),
          f.rect(140, 161, 196, 72, rx=14, fill=RAISED, stroke=SKY, sw=2),
          f.text(238, 188, "The agent", 16, weight=600, anchor="middle"),
          f.text(238, 208, "Claude Code, Codex", 12.5, MUTED, anchor="middle"),
          f.text(238, 224, "or OpenCode", 12.5, MUTED, anchor="middle"))
    for y, title, sub in ((70, "Your files", "code and docs"), (270, "Terminal", "tests and git")):
        f.add(f.rect(366, y, 120, 54, rx=12), f.text(426, y + 24, title, weight=600, anchor="middle"),
              f.text(426, y + 43, sub, 12.5, MUTED, anchor="middle"))
    f.add(f.rect(530, 50, 206, 124, rx=14),
          f.text(633, 78, "The AI model", 16, weight=600, anchor="middle"),
          f.text(548, 105, "Subscription", 13.5, weight=600), f.text(548, 122, "log in with your browser", 12.5, MUTED),
          f.text(548, 147, "API key", 13.5, weight=600), f.text(548, 164, "billed per use", 12.5, MUTED))
    f.add(f.rect(530, 206, 206, 130, rx=14),
          f.text(633, 234, "Outside services", 16, weight=600, anchor="middle"),
          f.text(633, 252, "added with MCP", 12.5, MUTED, anchor="middle"))
    for x, y, w, label, colour in ((548, 266, 74, "GitHub", INK), (630, 266, 90, "Database", INK),
                                   (548, 300, 74, "Browser", INK), (630, 300, 90, "and more", MUTED)):
        f.add(f.rect(x, y, w, 26, rx=8, fill=SEA, stroke=LINE),
              f.text(x + w / 2, y + 18, label, 13, colour, anchor="middle"))
    f.save()


# ---- Lesson 3 ------------------------------------------------------------------------------

def rhythm():
    f = Figure("rhythm", "rh", 760, 236, "The rhythm of a task: look, plan, do, check, commit",
               "Five steps in a row: look (read and explain, no changes), plan (agree on the steps), do (make the "
               "change), check (tests and git diff) and commit (save a checkpoint). If the check fails, go back to "
               "do and try again.", cycle=12)
    xs = [92, 236, 380, 524, 668]
    steps = [("Look", "read, no changes"), ("Plan", "agree on steps"), ("Do", "make the change"),
             ("Check", "tests and git diff"), ("Commit", "save a checkpoint")]
    spans = [[(0, 13)], [(15, 27)], [(29, 41), (58, 70)], [(43, 56), (72, 84)], [(86, 99)]]
    f.add(f.path("M 518 90 C 500 50, 398 50, 386 90", stroke=MUTED, sw=1.8, end=MUTED,
                 extra=' stroke-dasharray="4 5" stroke-opacity=".7"'),
          f.g(f.windows([(55, 62)]), f.path("M 518 90 C 500 50, 398 50, 386 90", stroke=PINK, sw=2.5, end=PINK)),
          f.text(452, 46, "not right? back to Do", 12.5, MUTED, anchor="middle"))
    for i, x in enumerate(xs[:-1]):
        f.add(f.path(f"M {x + 34} 118 L {xs[i + 1] - 36} 118", stroke=SKY, sw=2, end=SKY,
                     extra=' stroke-opacity=".7"'))
    for i, (x, (name, sub)) in enumerate(zip(xs, steps)):
        f.add(f.circle(x, 118, 30, fill=NODE, stroke=SKY),
              f.g(f.windows(spans[i]), f.circle(x, 118, 38, fill="none", stroke=SKY, sw=2, extra=' opacity=".45"'),
                  f.circle(x, 118, 30, fill=RAISED, stroke=SKY, sw=3)),
              f.text(x, 124, str(i + 1), 17, weight=600, anchor="middle"),
              f.text(x, 172, name, weight=600, anchor="middle"),
              f.text(x, 192, sub, 12.5, MUTED, anchor="middle"))
    f.add(f.g(f.windows([(45, 56)]), f.text(524, 222, "✗ 1 test failed", 13.5, PINK, 600, "middle")),
          f.g(f.windows([(74, 99)]), f.text(524, 222, "✓ all tests pass", 13.5, MINT, 600, "middle")))
    f.save()


def terminal():
    f = Figure("terminal", "tm", 760, 330, "A good request, start to finish",
               "A terminal session. You type: Make the tests pass. Fix the code, not the tests. The agent reads the "
               "spec and the code, runs the tests (1 failed, 10 passed), edits one line of clinic/vitals.py, runs the "
               "tests again (11 passed) and reports that the formula now matches the spec.", cycle=14)
    term = "#04121f"
    f.defs.append(f'<clipPath id="{f.p}-screen"><rect x="26" y="56" width="708" height="252"/></clipPath>')
    f.add(f.rect(24, 20, 712, 290, rx=12, fill=term, stroke=LINE),
          f.rect(25, 21, 710, 33, rx=11, fill="#0b2236", stroke=None),
          f.rect(25, 40, 710, 14, rx=0, fill="#0b2236", stroke=None),
          f.path("M 25 54 L 735 54", stroke=LINE, sw=1),
          f.circle(46, 37, 6, fill=PINK), f.circle(66, 37, 6, fill="#f2c14e"), f.circle(86, 37, 6, fill=MINT),
          f.text(380, 42, "clinic-lab: agent session", 12.5, MUTED, anchor="middle", mono=True))
    f.add(f.text(48, 90, f'<tspan fill="{SKY}">&gt;</tspan> Make the tests pass. Fix the code, not the tests.',
                 14, mono=True, raw=True))
    typing = f.keyframes("0%,3%{transform:translateX(0)}22%,100%{transform:translateX(450px)}",
                         timing="steps(46,end)", extra="transform:translateX(450px)")
    f.add(f'<g clip-path="url(#{f.p}-screen)">' + f.rect(62, 72, 450, 26, rx=0, fill=term, stroke=None, cls=typing)
          + "</g>")
    lines = [(25, 48, 124, bullet("Read docs/SPEC.md and clinic/vitals.py")),
             (33, 48, 152, bullet("Ran the tests")),
             (39, 68, 176, f'<tspan fill="{PINK}">1 failed, 10 passed</tspan>'),
             (49, 48, 206, bullet("Edited clinic/vitals.py (1 line)")),
             (57, 48, 234, bullet("Ran the tests")),
             (63, 68, 258, f'<tspan fill="{MINT}">11 passed</tspan>'),
             (72, 48, 290, "Done. MAP now matches section 2 of the spec.")]
    for start, x, y, content in lines:
        f.add(f.g(f.appear(start, dy=4), f.text(x, y, content, 14, mono=True, raw=True)))
    blink = f.keyframes("0%,49%{opacity:1}50%,100%{opacity:0}", duration=1.1, timing="steps(1,end)")
    f.add(f.g(f.appear(74, dy=0), f.rect(424, 277, 9, 17, rx=1, fill=SKY, stroke=None, cls=blink)))
    f.save()


def context_window():
    f = Figure("context-window", "cw", 760, 250, "Why a fresh chat helps",
               "Two bars showing the agent's working memory. One long chat fills up with task after task, old fixes "
               "and old logs until it is nearly full and old details get mixed in. A fresh chat for each task holds "
               "only the current task and leaves room to think.")
    f.add(f.text(32, 44, "The agent's working memory (its context window)", 17, INK, 600),
          f.text(32, 96, "One long chat", weight=600), f.text(32, 115, "task after task", 12.5, MUTED),
          f.text(32, 186, "A fresh chat per task", weight=600), f.text(32, 205, "/clear or /new", 12.5, MUTED, mono=True),
          f.rect(230, 78, 496, 36, rx=8, fill=SEA, stroke=LINE),
          f.rect(230, 168, 496, 36, rx=8, fill=SEA, stroke=LINE))
    x = 232
    segments = [("task 1", 84, "#2c6596", INK), ("its fixes", 84, "#2c6596", INK), ("task 2", 84, "#3479b0", INK),
                ("old logs", 80, "#3479b0", INK), ("task 3", 84, "#3f8bc9", INK), ("full", 66, DATA_PINK, CARD)]
    for i, (label, width, colour, ink) in enumerate(segments):
        f.add(f.g(f.grow(4 + i * 7), f.rect(x, 80, width, 32, rx=6, fill=colour, stroke=None),
                  f.text(x + width / 2, 101, label, 12.5, ink, 600 if ink == CARD else None, "middle")))
        x += width + 2
    f.add(f.g(f.appear(47), f.text(726, 138, "Nearly full. Old details get mixed in.", 13, PINK, anchor="end")),
          f.g(f.grow(56), f.rect(232, 170, 84, 32, rx=6, fill="#3f8bc9", stroke=None),
              f.text(274, 191, "task 3", 12.5, anchor="middle")),
          f.g(f.appear(62), f.text(332, 191, "Plenty of room to think.", 13, MUTED)))
    f.save()


# ---- Lesson 4 ------------------------------------------------------------------------------

def agents_md():
    f = Figure("agents-md", "am", 760, 330, "AGENTS.md points to longer docs",
               "Codex and OpenCode read AGENTS.md directly. Claude Code reads CLAUDE.md, which holds one line that "
               "pulls in AGENTS.md. AGENTS.md is short: the project, the commands, the rules, and a list of longer "
               "docs (the spec, the plan, progress notes and skills) that the agent reads only when it needs them.")
    flow = f.flow()
    for y, name in ((74, "Codex"), (130, "OpenCode"), (232, "Claude Code")):
        f.add(f.rect(24, y, 140, 40, rx=12), f.text(94, y + 25, name, weight=600, anchor="middle"))
    f.add(f.rect(196, 226, 136, 52, rx=10, fill=NODE, stroke=LINE),
          f.text(264, 248, "CLAUDE.md", 14, weight=600, anchor="middle"),
          f.text(264, 267, "@AGENTS.md", 12, MUTED, anchor="middle", mono=True))
    for d in ("M 164 94 C 260 94, 280 122, 366 122", "M 164 150 L 366 150", "M 164 252 L 192 252",
              "M 332 252 C 350 252, 350 244, 366 244"):
        f.add(f.path(d, sw=2, cls=flow, end=SKY, extra=' stroke-opacity=".85"'))
    f.add(f.text(464, 32, "read every session", 12.5, MUTED, anchor="middle"),
          f.text(668, 32, "read only when needed", 12.5, MUTED, anchor="middle"),
          f.path("M 372 58 Q 372 46 384 46 L 536 46 L 556 66 L 556 294 Q 556 306 544 306 L 384 306 "
                 "Q 372 306 372 294 Z", stroke=SKY, sw=2, fill=RAISED),
          f.path("M 536 46 L 536 66 L 556 66", stroke=SKY, sw=1.5),
          f.text(388, 76, "AGENTS.md", 16, weight=600))
    groups = [(12, [(104, "# Clinic toolkit", INK)]),
              (22, [(132, "## Commands", SKY), (152, "test: pytest -q", INK)]),
              (32, [(180, "## Rules", SKY), (200, "the spec is the truth", INK)]),
              (42, [(228, "## Read when needed", SKY), (248, "docs/SPEC.md", MUTED), (268, "docs/PROGRESS.md", MUTED),
                    (288, ".agents/skills/", MUTED)])]
    for start, lines in groups:
        f.add(f.g(f.appear(start, dy=4), *[f.text(388, y, s, 12, colour, mono=True) for y, s, colour in lines]))
    for i, name in enumerate(("docs/SPEC.md", "docs/PLAN.md", "docs/PROGRESS.md", ".agents/skills/")):
        y = 56 + i * 52
        f.add(f.g(f.appear(54 + i * 6, dy=0),
                  f.path(f"M 560 {y + 20} L 596 {y + 20}", sw=2, end=SKY, extra=' stroke-opacity=".85"'),
                  f.rect(600, y, 136, 40, rx=10, fill=NODE, stroke=LINE),
                  f.text(668, y + 25, name, 12, anchor="middle", mono=True)))
    f.save()


def agents_md_sizes():
    f = Figure("agents-md-sizes", "sz", 760, 272, "How long experienced developers keep their rules file",
               "Bar chart of lines in the main AGENTS.md or CLAUDE.md: Peter Steinberger about 800 lines before "
               "cutting and 120 after, OpenAI's team about 100, Mitchell Hashimoto's Ghostty about 40. A line marks "
               "Anthropic's advice to stay under 200.")
    base, scale = 250, 0.5
    f.add(f.text(32, 44, "How long experienced developers keep their rules file", 18, INK, 600),
          f.text(32, 67, "Lines in the main AGENTS.md or CLAUDE.md", 14, MUTED),
          f.path(f"M {base + 200 * scale} 84 L {base + 200 * scale} 226", stroke=NEUTRAL, sw=1.5),
          f.text(base + 200 * scale, 248, "Anthropic's advice: under 200", 12.5, MUTED, anchor="middle"))
    rows = [("Steinberger, before", 800, "about 800", NEUTRAL), ("Steinberger, after", 120, "120", DATA_SKY),
            ("OpenAI's team", 100, "about 100", DATA_SKY), ("Hashimoto (Ghostty)", 40, "about 40", DATA_SKY)]
    for i, (name, lines, label, colour) in enumerate(rows):
        y = 90 + i * 34
        width = lines * scale
        f.add(f.text(32, y + 16, name),
              f.g(f.once("from{transform:scaleX(0)}to{transform:none}", 0.9, 0.2 + i * 0.25,
                         "transform-box:fill-box;transform-origin:left center"),
                  f"<title>{esc(name)}: {esc(label)} lines</title>",
                  f.rect(base, y, width, 22, rx=4, fill=colour, stroke=None)),
              f.g(f.once("from{opacity:0}to{opacity:1}", 0.5, 0.8 + i * 0.25),
                  f.text(base + width + 8, y + 16, label, 14, weight=600)))
    f.add(f.path(f"M {base} 84 L {base} 226", stroke="rgba(143,211,255,.35)", sw=1))
    f.save()


# ---- Lesson 5 ------------------------------------------------------------------------------

def skills():
    f = Figure("skills", "sk", 760, 330, "A skill loads only when the task needs it",
               "The agent always has AGENTS.md and a one-line description of each skill. When you ask for a new "
               "severe_hypertension flag, the add-vital-rule description matches, so the agent reads that skill's "
               "full SKILL.md: update the spec first, test the exact boundary, change the code until the tests pass, "
               "and never edit old tests.", cycle=11)
    f.add(f.text(24, 86, "you ask", 12.5, MUTED),
          f.g(f.appear(4), f.rect(24, 96, 230, 74, rx=16, fill=NODE, stroke=SKY),
              f.text(40, 124, "Add a new flag:"),
              f.text(40, 150, "severe_hypertension", 13, mono=True)),
          f.rect(290, 24, 446, 286, rx=14, fill=SEA, stroke=LINE),
          f.text(306, 52, "What the agent has loaded", 15, weight=600),
          f.text(720, 52, "its context", 12.5, MUTED, anchor="end"),
          f.rect(306, 66, 414, 32, rx=8, fill=NODE, stroke=None),
          f.text(320, 87, f'AGENTS.md <tspan fill="{MUTED}">(always)</tspan>', 13.5, raw=True))
    strips = [("add-vital-rule", "add or change a flag or threshold"), ("release", "steps to ship a new version"),
              ("weekly-report", "build the weekly summary")]
    for i, (name, desc) in enumerate(strips):
        y = 108 + i * 38
        f.add(f.rect(306, y, 414, 30, rx=8, fill=NODE, stroke=None))
        if i == 0:
            f.add(f.g(f.appear(24, dy=0), f.rect(306, y, 414, 30, rx=8, fill=RAISED, stroke=SKY, sw=2)))
        f.add(f.text(320, y + 20, f'<tspan font-weight="600">{name}</tspan><tspan fill="{MUTED}">: {desc}</tspan>',
                     13, raw=True))
    f.add(f.g(f.draw(14, 22), f.path("M 256 133 C 282 133, 280 123, 302 123", sw=2, extra=' pathLength="1"')),
          f.g(f.appear(22, dy=0), f.path("M 296 123 L 302 123", sw=2, end=SKY)),
          f.g(f.appear(32, dy=0), f.path("M 722 123 C 732 123, 732 262, 724 262", sw=1.8, end=SKY)),
          f.g(f.grow(36, origin="top center"), f.rect(306, 226, 414, 74, rx=8, fill=RAISED, stroke=SKY),
              f.text(320, 248, "add-vital-rule/SKILL.md, read in full", 13.5, weight=600),
              f.text(320, 271, "1. Update the spec first", 12.5), f.text(320, 290, "2. Test the exact boundary", 12.5),
              f.text(522, 271, "3. Code until tests pass", 12.5), f.text(522, 290, "4. Never edit old tests", 12.5)))
    f.save()


# ---- Lesson 6 ------------------------------------------------------------------------------

def stop_hook():
    f = Figure("stop-hook", "sh", 760, 290, "A Stop hook that won't let the agent quit early",
               "The agent says it's done. The Stop hook runs the tests. If they fail, the hook exits with code 2, so "
               "the agent keeps working and fixes the code, then tries to stop again. When the tests pass, it's "
               "finished.", cycle=12)
    token = f.timeline([(0, "transform:translate(109px,66px)"), (1.0, "transform:translate(350px,66px)"),
                        (1.4, "transform:translate(350px,66px)"), (2.0, "transform:translate(560px,66px)"),
                        (2.8, "transform:translate(560px,196px)"), (4.2, "transform:translate(109px,196px)"),
                        (5.0, "transform:translate(109px,66px)"), (6.0, "transform:translate(350px,66px)"),
                        (6.4, "transform:translate(350px,66px)"), (7.0, "transform:translate(560px,66px)"),
                        (7.6, "transform:translate(689px,66px)"), (12, "transform:translate(689px,66px)")],
                       extra="transform:translate(109px,66px)")
    f.add(f.circle(0, 0, 8, fill=PINK, stroke=CARD, sw=3, cls=token))
    edges = [("M 194 66 L 242 66", SKY), ("M 454 66 L 510 66", SKY), ("M 606 66 L 638 66", MINT),
             ("M 560 100 L 560 166", PINK), ("M 460 196 L 198 196", SKY), ("M 109 170 L 109 96", SKY)]
    for d, colour in edges:
        f.add(f.path(d, stroke=colour, sw=2, end=colour, extra=' stroke-opacity=".85"'))
    f.add(f.text(622, 56, "yes", 12.5, MINT, anchor="middle"), f.text(572, 138, "no", 12.5, PINK))
    boxes = [(24, 40, 170, "Agent", "“I'm done.”", SKY), (246, 40, 208, "Stop hook", "runs the tests", SKY),
             (24, 170, 170, "Agent fixes", "the code", SKY)]
    for x, y, w, title, sub, colour in boxes:
        f.add(f.rect(x, y, w, 52, rx=12, stroke=colour), f.text(x + w / 2, y + 22, title, weight=600, anchor="middle"),
              f.text(x + w / 2, y + 41, sub, 13.5, MUTED, anchor="middle"))
    f.add('<polygon points="560,32 606,66 560,100 514,66" fill="#0f3152" stroke="#8fd3ff" stroke-width="1.5"/>',
          f.text(560, 71, "pass?", 14, weight=600, anchor="middle"),
          f.rect(642, 44, 94, 44, rx=12, stroke=MINT), f.text(689, 71, "✓ done", 15, MINT, 600, "middle"),
          f.rect(460, 170, 200, 52, rx=12, stroke=PINK), f.text(560, 192, "✗ exit code 2", 15, PINK, 600, "middle"),
          f.text(560, 211, "not done: keep working", 13.5, MUTED, anchor="middle"),
          f.g(f.windows([(12, 23)]), f.text(350, 122, "1 test failed", 13.5, PINK, 600, "middle")),
          f.g(f.windows([(53, 99)], still=True), f.text(350, 122, "all tests pass", 13.5, MINT, 600, "middle")),
          f.text(24, 266, "The hook lives in .claude/settings.json. Exit code 2 tells Claude Code it isn't done yet.",
                 13, MUTED))
    f.save()


# ---- Lesson 7 ------------------------------------------------------------------------------

def ralph_loop():
    cycle = 18.0
    f = Figure("ralph-loop", "rl", 760, 306, "A loop that works through a to-do list",
               "Five rounds. Each round a fresh agent starts, does one unchecked item from docs/TODO.md, and the "
               "script runs the tests and commits only if they pass. Round 3 fails, so nothing is committed and "
               "round 4 tries the same item again. After round 5 every item is checked and git has four commits.",
               cycle=cycle)
    starts = [0.4 + r * 3.0 for r in range(5)]
    hold_end = 17.4
    items = ["pulse_pressure", "hypothermia", "load_patients", "summarize"]
    outcomes = [(0, True), (1, True), (2, False), (2, True), (3, True)]  # (item, tests pass?) per round

    def span(t0, t1):
        return (t0 / cycle * 100, t1 / cycle * 100)

    for x, w, title in ((24, 226, "docs/TODO.md"), (272, 216, None), (510, 226, "git log")):
        f.add(f.rect(x, 36, w, 206, rx=14, fill=SEA, stroke=LINE))
        if title:
            f.add(f.text(x + 16, 62, title, 15, weight=600, mono=title.startswith("docs")))
    for r, start in enumerate(starts):
        f.add(f.g(f.windows([span(start, start + 2.95)]), f.text(380, 62, f"Round {r + 1}", 15, weight=600,
                                                                    anchor="middle")))
    f.add(f.g(f.windows([span(starts[-1] + 3.0, hold_end)], still=True),
              f.text(380, 62, "All done", 15, MINT, 600, "middle")))
    for i, name in enumerate(items):
        y = 98 + i * 34
        done_at = next(starts[r] + 2.1 for r, (item, ok) in enumerate(outcomes) if item == i and ok)
        f.add(f.rect(40, y - 13, 16, 16, rx=3, fill="none", stroke=SKY),
              f.g(f.windows([span(done_at, hold_end)], still=True),
                  f.path(f"M 43 {y - 5} L 47 {y - 1} L 53 {y - 9}", stroke=MINT, sw=2.5)),
              f.text(66, y, name, 13, mono=True))
    highlight = [(0, "opacity:0;transform:translateY(0px)"), (starts[0] - 0.05, "opacity:0;transform:translateY(0px)")]
    for start in starts:
        for k in range(4):
            t0 = start + 0.6 * k
            t1 = start + 0.6 * (k + 1) - 0.05 if k < 3 else start + 2.9
            highlight += [(t0, f"opacity:1;transform:translateY({34 * k}px)"),
                          (t1, f"opacity:1;transform:translateY({34 * k}px)")]
    highlight += [(starts[-1] + 2.95, "opacity:0;transform:translateY(0px)"), (cycle, "opacity:0;transform:translateY(0px)")]
    f.add(f.rect(282, 79, 196, 28, rx=8, fill=RAISED, stroke=None, cls=f.timeline(highlight, extra="opacity:0")))
    for k, step in enumerate(("1. fresh agent starts", "2. does one item", "3. script runs tests",
                              "4. commit if they pass")):
        f.add(f.text(292, 98 + 34 * k, step, 14))
    badge = [(0, "transform:scale(1);opacity:.5")]
    for start in starts:
        badge += [(start, "transform:scale(1);opacity:.5"), (start + 0.15, "transform:scale(1.9);opacity:1"),
                  (start + 0.6, "transform:scale(1);opacity:.5")]
    badge.append((cycle, "transform:scale(1);opacity:.5"))
    f.add(f.g(f.timeline(badge, timing="ease-out", extra="transform-box:fill-box;transform-origin:center"),
              "<title>A fresh agent starts each round</title>", f.circle(466, 57, 6, fill=SKY)))
    row = 0
    for r, (item, ok) in enumerate(outcomes):
        t = starts[r] + 2.1
        if ok:
            f.add(f.g(f.windows([span(starts[r] + 2.1, starts[r] + 2.95)]),
                      f.text(380, 232, "✓ tests pass: committed", 13, MINT, 600, "middle")),
                  f.g(f.windows([span(t, hold_end)], still=True), f.circle(532, 93 + row * 34, 5, fill=MINT),
                      f.text(544, 98 + row * 34, f"round {r + 1} · {items[item]}", 12.5, mono=True)))
            row += 1
        else:
            f.add(f.g(f.windows([span(starts[r] + 2.1, starts[r] + 2.95)]),
                      f.text(380, 232, "✗ tests fail: no commit", 13, PINK, 600, "middle")))
    f.add(f.text(24, 278, "Each round starts with a fresh memory, so anything worth keeping lives in files and git.",
                 14, MUTED))
    f.save()


# ---- Lesson 8 ------------------------------------------------------------------------------

def worktrees():
    f = Figure("worktrees", "wt", 760, 420, "One shared folder compared with git worktrees",
               "Top: two agents in one folder both edit triage.py, and one agent's half-finished edit breaks the "
               "other's tests. Bottom: with worktrees, agent A and agent B each get their own folder on their own "
               "branch, make commits, and both branches are merged back into main.", cycle=12)
    flow = f.flow()
    burst = f.keyframes("0%,100%{transform:scale(.7);opacity:.55}50%{transform:scale(1.15);opacity:1}",
                        duration=1.6, extra="transform-box:fill-box;transform-origin:center")
    f.add(f.text(32, 48, "One folder, two agents", 16, weight=600),
          f.rect(32, 64, 330, 96, rx=12, fill=SEA, stroke=LINE),
          f.path("M 104 112 L 138 112", sw=2, cls=flow, end=SKY), f.path("M 290 112 L 256 112", sw=2, cls=flow,
                                                                          end=DATA_PINK, stroke=DATA_PINK),
          f.circle(82, 112, 20, fill=RAISED, stroke=SKY), f.text(82, 118, "A", 16, weight=600, anchor="middle"),
          f.circle(312, 112, 20, fill=RAISED, stroke=DATA_PINK), f.text(312, 118, "B", 16, weight=600, anchor="middle"),
          f.rect(142, 96, 110, 32, rx=8, fill=NODE, stroke=SKY),
          f.text(197, 117, "triage.py", 13, anchor="middle", mono=True),
          f.g(burst, '<polygon points="197,70 201,80 212,78 204,86 210,95 199,90 192,98 191,88 181,86 190,81" '
                     f'fill="{PINK}"/>'),
          f.text(392, 96, "Both edit the same files.", 15, weight=600),
          f.text(392, 120, "One agent's half-finished edit", 14, MUTED),
          f.text(392, 140, "breaks the other's tests.", 14, MUTED),
          f.path("M 24 184 L 736 184", stroke=LINE, sw=1),
          f.text(32, 218, "Worktrees: a folder and a branch each", 16, weight=600))
    f.add(f.path("M 96 316 L 716 316", stroke=NEUTRAL, sw=3), f.text(86, 321, "main", 12.5, MUTED, anchor="end", mono=True))
    branch_a = "M 180 316 C 210 316, 210 268, 240 268 L 470 268 C 500 268, 500 316, 530 316"
    branch_b = "M 180 316 C 210 316, 210 364, 240 364 L 530 364 C 560 364, 560 316, 590 316"
    f.add(f.path(branch_a, stroke=SKY, sw=3, cls=f.draw(5, 42), extra=' pathLength="1"'),
          f.path(branch_b, stroke=DATA_PINK, sw=3, cls=f.draw(10, 52), extra=' pathLength="1"'),
          f.g(f.appear(8, dy=0), f.text(250, 256, "agent A · ../app-feature-a", 12.5, SKY, mono=True)),
          f.g(f.appear(13, dy=0), f.text(250, 392, "agent B · ../app-feature-b", 12.5, PINK, mono=True)),
          f.g(f.appear(46, dy=0), f.text(560, 300, "merge", 12.5, MUTED, anchor="middle")))
    for cx, cy, colour in ((120, 316, NEUTRAL), (180, 316, NEUTRAL)):
        f.add(f.circle(cx, cy, 6, fill=colour, stroke=CARD, sw=2))
    for cx, cy, colour, start in ((300, 268, SKY, 16), (410, 268, SKY, 28), (310, 364, DATA_PINK, 22),
                                  (450, 364, DATA_PINK, 36), (530, 316, SKY, 44), (590, 316, DATA_PINK, 54),
                                  (670, 316, NEUTRAL, 62)):
        f.add(f.circle(cx, cy, 6, fill=colour, stroke=CARD, sw=2, cls=f.pop(start)))
    f.save()


FIGURES = [chatbot_vs_agent, time_horizon, felt_vs_measured, connections, rhythm, terminal, context_window,
           agents_md, agents_md_sizes, skills, stop_hook, ralph_loop, worktrees]

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for make in FIGURES:
        make()
    print(f"wrote {len(FIGURES)} figures to {OUT}")
