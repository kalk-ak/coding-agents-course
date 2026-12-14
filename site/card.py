"""Draw the link-preview card (public/og.png, 1200x630).

This is the picture Slack, Piazza, Discord, iMessage, LinkedIn and X show when someone
pastes the site's link. It uses the site's colours, title font and agent loop.

Run:  python3 site/card.py      (needs chromium on the PATH and an internet connection for the fonts)
"""
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "og.png"
W, H = 1200, 630

SEA, DEEP, PANEL = "#0a2540", "#061b30", "#0f3152"
SKY, INK, MUTED, PINK = "#8fd3ff", "#eef5fb", "#a8c0d6", "#ff5c8a"


def loop_svg():
    """The agent loop from the top of the site, drawn on a 540 x 560 canvas."""
    cx, cy, r = 270, 300, 168
    pill_w, pill_h = 196, 48
    stations = [(-90, "Reads your files"), (0, "Changes the code"), (90, "Runs the tests"), (180, "Reads the result")]

    def at(deg, radius=r):
        return cx + radius * math.cos(math.radians(deg)), cy + radius * math.sin(math.radians(deg))

    def clear_of_pill(deg, step):
        """Walk round the circle from a station until the point sits just outside its pill."""
        sx, sy = at(deg)
        a = deg
        while True:
            a += step
            x, y = at(a)
            if abs(x - sx) > pill_w / 2 + 12 or abs(y - sy) > pill_h / 2 + 12:
                return a

    parts = []
    # Arcs between the stations, clockwise, each ending in an arrowhead.
    for start in (-90, 0, 90, 180):
        a0, a1 = clear_of_pill(start, 0.5), clear_of_pill(start + 90, -0.5) - 4
        x0, y0 = at(a0)
        x1, y1 = at(a1)
        parts.append(f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" '
                     f'stroke="{SKY}" stroke-width="3" stroke-linecap="round" marker-end="url(#head)"/>')
    # The task moving round the loop.
    tx, ty = at(-42)
    parts.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="11" fill="{PINK}" stroke="{SEA}" stroke-width="4"/>')
    # "You ask" coming in at the top.
    parts.append(f'<text x="{cx}" y="30" text-anchor="middle" font-size="21" font-weight="600" fill="{INK}">You ask</text>')
    parts.append(f'<path d="M{cx} 44 V{cy - r - pill_h / 2 - 10}" stroke="{SKY}" stroke-width="3" marker-end="url(#head)"/>')
    # The way out: done, and it tells you.
    lx, ly = at(180)
    parts.append(f'<path d="M{lx - 30:.1f} {ly + pill_h / 2 + 2:.1f} C{lx - 30:.1f} {ly + 150:.1f} {lx + 10:.1f} {cy + r + 50:.1f} '
                 f'{lx + 70:.1f} {cy + r + 66:.1f}" fill="none" stroke="{PINK}" stroke-width="3" marker-end="url(#pinkhead)"/>')
    parts.append(f'<text x="{lx + 84:.1f}" y="{cy + r + 74:.1f}" font-size="21" font-weight="600" fill="{INK}">Done? It tells you</text>')
    # The four stations.
    for deg, label in stations:
        x, y = at(deg)
        parts.append(f'<rect x="{x - pill_w / 2:.1f}" y="{y - pill_h / 2:.1f}" width="{pill_w}" height="{pill_h}" rx="{pill_h / 2}" '
                     f'fill="{PANEL}" stroke="{SKY}" stroke-width="2.5"/>')
        parts.append(f'<text x="{x:.1f}" y="{y + 7:.1f}" text-anchor="middle" font-size="20" font-weight="600" fill="{INK}">{label}</text>')

    defs = (f'<defs><marker id="head" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            f'<path d="M0 0 L10 5 L0 10 z" fill="{SKY}"/></marker>'
            f'<marker id="pinkhead" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            f'<path d="M0 0 L10 5 L0 10 z" fill="{PINK}"/></marker></defs>')
    return (f'<svg viewBox="0 0 540 560" width="540" height="560" font-family="\'Hanken Grotesk\',sans-serif" '
            f'aria-hidden="true">{defs}{"".join(parts)}</svg>')


PAGE = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@300;400;600&display=block" rel="stylesheet">
<style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;background:radial-gradient(circle at 78% 52%,{PANEL} 0,{SEA} 46%,{DEEP} 100%);
  color:{INK};font-family:"Hanken Grotesk",sans-serif}}
.bar{{position:absolute;top:0;left:0;height:8px;width:41%;background:{PINK};border-radius:0 4px 4px 0}}
.text{{position:absolute;left:76px;top:78px;width:560px}}
.eyebrow{{margin:0;font-size:22px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:{SKY}}}
h1{{margin:22px 0 0;font-size:90px;line-height:1.0;font-weight:300;letter-spacing:-.01em}}
.tools{{margin:34px 0 0;font-size:31px;font-weight:600;color:{INK}}}
.meta{{margin:12px 0 0;font-size:25px;color:{MUTED}}}
.url{{position:absolute;left:76px;bottom:56px;font-size:23px;font-weight:600;color:{MUTED}}}
.url b{{color:{PINK};font-weight:600}}
.loop{{position:absolute;right:46px;top:36px}}
</style></head>
<body>
<div class="bar"></div>
<div class="text">
  <p class="eyebrow">A short course</p>
  <h1>Working with coding agents</h1>
  <p class="tools">Claude Code, Codex and OpenCode</p>
  <p class="meta">8 quick lessons, about 15 minutes in all</p>
</div>
<p class="url"><b>&rarr;</b> coding-agents-course.vercel.app</p>
<div class="loop">{loop_svg()}</div>
</body></html>
"""


def main():
    browser = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
    if not browser:
        raise SystemExit("needs chromium (or google-chrome) on the PATH")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "card.html"
        page.write_text(PAGE)
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        "--virtual-time-budget=8000", f"--window-size={W},{H}", f"--screenshot={OUT}",
                        page.as_uri()], check=True, capture_output=True, timeout=120)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
