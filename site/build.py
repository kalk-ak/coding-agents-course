#!/usr/bin/env python3
"""Build public/index.html: the whole course as one web page, made from the Markdown files.

Run it again after editing any lesson:   python3 site/build.py
Needs pandoc on the PATH. Run site/figures.py first if you changed a figure.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "index.html"
LAB_REPO = "https://github.com/kalk-ak/coding-agents-lab"
COURSE_REPO = "https://github.com/kalk-ak/coding-agents-course"
SITE = "https://coding-agents-course.vercel.app"  # link previews need full URLs

# Short names for the route strip, in lesson order.
SHORT_NAMES = ["What it is", "Set up", "Using it", "Your folder", "Skills", "Checking", "Loops",
               "Many agents"]


def markdown_to_html(markdown_text, id_prefix):
    """Convert GitHub-style Markdown to an HTML fragment, one heading level down."""
    result = subprocess.run(
        ["pandoc", "-f", "gfm", "-t", "html", "--syntax-highlighting=none",
         "--shift-heading-level-by=1", f"--id-prefix={id_prefix}-", "--wrap=none"],
        input=markdown_text, capture_output=True, text=True, check=True)
    return result.stdout


def dress_up(fragment):
    """Put tables in scroll boxes and the "Try it" line of each lesson in a panel."""
    fragment = fragment.replace("<table>", '<div class="scroll"><table>')
    fragment = fragment.replace("</table>", "</table></div>")
    return re.sub(r"(<p><strong>Try it:</strong>.*?</p>)", r'<div class="panel try">\1</div>', fragment,
                  flags=re.S)


def inline_figures(fragment):
    """Swap each figure image for the SVG itself, so it can use the page's fonts and start on scroll."""
    def swap(match):
        name = match.group(1)
        svg = (ROOT / "figures" / f"{name}.svg").read_text().strip()
        return f'<figure class="figure" data-fig="{name}"><div class="fig-scroll">{svg}</div></figure>'
    return re.sub(r'<p><img src="(?:\.\./)?figures/([a-z0-9-]+)\.svg"[^>]*/?></p>', swap, fragment)


def fix_links(fragment):
    """Point links between the Markdown files at sections of this page."""
    fragment = re.sub(r'href="(?:lessons/)?0(\d)_[a-z_]+\.md"', r'href="#lesson-\1"', fragment)
    for target, anchor in (("cheat_sheet.md", "#cheat-sheet"), ("practice.md", "#lab"), ("sources.md", "#sources")):
        fragment = fragment.replace(f'href="lessons/{target}"', f'href="{anchor}"')
        fragment = fragment.replace(f'href="{target}"', f'href="{anchor}"')
    return fragment


def page_part(path, prefix):
    return inline_figures(dress_up(fix_links(markdown_to_html(path.read_text(), prefix))))


def build():
    readme = (ROOT / "README.md").read_text()
    # The hero and the lesson strip already cover the top of the README; the build notes are for GitHub.
    intro = readme[readme.index("## Practice"):readme.index("## How the site is built")]
    sections = [f'<section id="start" class="lesson">{fix_links(markdown_to_html(intro, "start"))}</section>']

    lesson_paths = sorted((ROOT / "lessons").glob("0*.md"))
    titles = [path.read_text().splitlines()[0].split(": ", 1)[1] for path in lesson_paths]
    route_items = []
    for number, path in enumerate(lesson_paths, start=1):
        if number < len(lesson_paths):
            next_link = (f'<a class="next" href="#lesson-{number + 1}">Next: Lesson {number + 1}, '
                         f'{titles[number]} <span aria-hidden="true">→</span></a>')
        else:
            next_link = '<a class="next" href="#cheat-sheet">Next: the cheat sheet <span aria-hidden="true">→</span></a>'
        sections.append(f'<section id="lesson-{number}" class="lesson" data-lesson="{number}">'
                        f'{page_part(path, f"l{number}")}{next_link}<div class="end" data-lesson="{number}"></div>'
                        f'</section>')
        route_items.append(f'<li data-lesson="{number}"><a href="#lesson-{number}"><span class="n">{number}</span>'
                           f'{SHORT_NAMES[number - 1]}</a></li>')

    sections.append(f'<section id="cheat-sheet" class="lesson wide">'
                    f'{page_part(ROOT / "lessons" / "cheat_sheet.md", "cheat")}</section>')
    sections.append(f'<section id="lab" class="lesson">{page_part(ROOT / "lessons" / "practice.md", "lab")}</section>')
    sections.append(f'<section id="sources" class="lesson">{page_part(ROOT / "lessons" / "sources.md", "sources")}'
                    f'</section>')
    route_items.append('<li><a href="#cheat-sheet"><span class="n">≡</span>Cheat sheet</a></li>')
    route_items.append('<li><a href="#lab"><span class="n">+</span>Practice</a></li>')

    page = (TEMPLATE.replace("{{ROUTE}}", "\n".join(route_items))
            .replace("{{SECTIONS}}", "\n".join(sections))
            .replace("{{LAB_REPO}}", LAB_REPO).replace("{{COURSE_REPO}}", COURSE_REPO).replace("{{SITE}}", SITE)
            .replace("{{LESSON_COUNT}}", str(len(lesson_paths))))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page)
    print(f"wrote {OUT} ({len(page) // 1024} KB)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Working with coding agents</title>
<meta name="description" content="A short course on using AI coding agents well: Claude Code, Codex and OpenCode. Eight quick lessons with animated diagrams, a cheat sheet and a practice project.">
<meta property="og:title" content="Working with coding agents">
<meta property="og:description" content="A short course on using Claude Code, Codex and OpenCode well. Eight quick lessons, about 15 minutes of reading.">
<meta property="og:type" content="website">
<meta property="og:url" content="{{SITE}}/">
<meta property="og:image" content="{{SITE}}/og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Working with coding agents: a short course on Claude Code, Codex and OpenCode, next to a diagram of the agent loop.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Working with coding agents">
<meta name="twitter:description" content="A short course on using Claude Code, Codex and OpenCode well. Eight quick lessons, about 15 minutes of reading.">
<meta name="twitter:image" content="{{SITE}}/og.png">
<link rel="canonical" href="{{SITE}}/">
<meta name="theme-color" content="#0a2540">
<meta name="claude:search" content="A short course on using AI coding agents (Claude Code, Codex and OpenCode), on one long page. Eight short lessons with animated diagrams and charts, each with an optional exercise on a practice project, plus a command cheat sheet. Deep navy page with a looping diagram of how an agent works; reads like a handbook or tutorial.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230a2540'/%3E%3Ccircle cx='16' cy='16' r='9' fill='none' stroke='%238fd3ff' stroke-width='3'/%3E%3Ccircle cx='22.4' cy='9.6' r='3.4' fill='%23ff5c8a'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@300;400;600&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
<style>
/* VOICE everyday learning: calm and plain, a course you can read in one sitting
   IDEA an atlas plate: the agent's loop drawn like a route on a sea chart
   PICTURE the agent loop: a ring with four stations and a marker travelling round it
   COLOUR deep sea #0a2540 ground in both themes, sky #8fd3ff, white, signal pink #ff5c8a
   TYPE Hanken Grotesk 300 very large + Hanken Grotesk; JetBrains Mono for code
   LAYOUT three strips on one axis: the loop band (tallest), the lesson route, then the lessons */
:root{color-scheme:dark;--sea:#0a2540;--deep:#061b30;--panel:#0f3152;--sky:#8fd3ff;--ink:#eef5fb;--muted:#a8c0d6;--pink:#ff5c8a;--mint:#5fe0a8;--line:rgba(143,211,255,.22)}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:84px;scroll-behavior:smooth}
body{margin:0;background:var(--sea);color:var(--ink);font:17px/1.65 "Hanken Grotesk",system-ui,sans-serif;overflow-x:clip}
a{color:var(--sky)}
.progress{position:fixed;inset:0 0 auto 0;height:3px;background:var(--pink);transform-origin:0 50%;transform:scaleX(0);z-index:20;pointer-events:none}
.band{padding-block:clamp(28px,4vw,64px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.hero{max-width:1240px;margin:0 auto}
.hero h1{font-weight:300;font-size:clamp(40px,7vw,76px);line-height:1.05;letter-spacing:-.02em;margin:0 0 14px;color:#fff;text-wrap:balance}
.lead{font-size:clamp(17px,2vw,20px);color:var(--muted);max-width:44em;margin:0}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:10px 18px;border-radius:999px;border:1.5px solid var(--sky);color:var(--ink);text-decoration:none;font-weight:600;font-size:15px;transition:background .2s,transform .2s,border-color .2s}
.btn.primary{background:var(--sky);color:var(--sea)}
.btn:hover,.btn:focus-visible{transform:translateY(-2px);border-color:var(--pink)}
.btn.primary:hover,.btn.primary:focus-visible{background:#b9e4ff}
.fig{position:relative;min-height:380px;margin-top:clamp(16px,3vw,32px)}
.fig>svg{position:absolute;inset:0;width:100%;height:100%}
.fig text{font:600 14px "Hanken Grotesk",system-ui,sans-serif;fill:var(--ink)}
.fig .soft{font-weight:400;fill:var(--muted)}
.route{background:var(--deep);border-block:1px solid var(--line)}
.route ol{display:flex;list-style:none;margin:0 auto;padding:0 max(5vw,16px);max-width:1240px;overflow-x:auto;scrollbar-width:none}
.route li{flex:1 0 auto;position:relative}
.route li::before{content:"";position:absolute;left:0;right:0;top:27px;height:3px;background:var(--sky);opacity:.35;transition:opacity .4s}
.route li.done::before{opacity:.9}
.route li:first-child::before{left:30px}
.route li:last-child::before{right:calc(100% - 30px)}
.route a{position:relative;display:flex;flex-direction:column;gap:6px;padding:12px 14px;color:var(--muted);text-decoration:none;font-size:14px;white-space:nowrap;min-height:44px;transition:color .3s}
.route a.current{color:#fff}
.route .n{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--sea);border:3px solid var(--sky);font-weight:600;font-size:14px;color:var(--ink);transition:background .3s,border-color .3s,box-shadow .3s}
.route a.current .n{box-shadow:0 0 0 5px rgba(255,92,138,.35);border-color:var(--pink)}
.route li.done .n{background:var(--sky);color:var(--sea);font-size:0}
.route li.done .n::before{content:"✓";font-size:15px}
.route li.just-done .n{animation:pop .7s ease-out}
@keyframes pop{0%{transform:scale(1)}40%{transform:scale(1.45)}100%{transform:scale(1)}}
.route a:hover .n,.route a:focus-visible .n{border-color:var(--pink)}
@media(min-width:900px){.route{position:sticky;top:0;z-index:5}}
main{padding-bottom:48px}
.lesson{max-width:880px;margin:0 auto;padding:clamp(36px,5vw,64px) max(5vw,16px) 8px}
.lesson.wide{max-width:1040px}
.lesson+.lesson{border-top:1px solid var(--line)}
.lesson h2{font-weight:300;font-size:clamp(32px,4.4vw,46px);line-height:1.08;letter-spacing:-.02em;color:#fff;margin:0 0 20px;text-wrap:balance}
.lesson h3{font-size:22px;line-height:1.25;color:var(--sky);margin:34px 0 10px}
.lesson li{margin-block:4px}
code{font:15px/1.5 "JetBrains Mono",ui-monospace,monospace;background:rgba(143,211,255,.12);padding:1px 5px;border-radius:4px;overflow-wrap:break-word}
pre{position:relative;background:var(--deep);border:1px solid var(--line);border-radius:10px;padding:44px 18px 16px;overflow-x:auto;margin:14px 0}
pre code{background:none;padding:0;overflow-wrap:normal;white-space:pre;font-size:14px}
.copy{position:absolute;top:8px;right:8px;min-height:32px;padding:4px 12px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);font:600 13px "Hanken Grotesk",sans-serif;cursor:pointer}
.copy:hover,.copy:focus-visible{border-color:var(--sky)}
blockquote{margin:14px 0;padding:6px 0 6px 18px;border-left:3px solid var(--sky);color:var(--ink)}
blockquote p{margin:6px 0}
.scroll{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:9px 12px 9px 0;border-bottom:1px solid var(--line)}
th{color:var(--sky);font-weight:600;white-space:nowrap}
.figure{margin:28px 0}
.fig-scroll{overflow-x:auto;border-radius:16px}
.figure svg{display:block;width:100%;height:auto}
.swipe{margin:6px 2px 0;font-size:13px;color:var(--muted)}
.panel{border-radius:14px;padding:2px clamp(16px,3vw,26px);margin:30px 0}
.try{background:var(--panel);border-left:4px solid var(--pink)}
.try strong:first-child{color:var(--sky)}
.next{display:inline-flex;align-items:center;gap:10px;margin:8px 0 28px;padding:12px 20px;border-radius:12px;background:var(--deep);border:1px solid var(--line);color:var(--ink);text-decoration:none;font-weight:600;transition:border-color .2s,transform .2s}
.next span{color:var(--pink);transition:transform .2s}
.next:hover,.next:focus-visible{border-color:var(--sky);transform:translateY(-2px)}
.next:hover span,.next:focus-visible span{transform:translateX(4px)}
.end{height:1px}
.note{color:var(--muted);font-size:15px}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:14px;text-align:center}
footer a{color:var(--sky)}
a:focus-visible,button:focus-visible{outline:2px solid var(--pink);outline-offset:2px}
/* Motion: the hero settles in, paragraphs rise as they arrive, figures play when on screen. */
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
.hero h1{animation:rise .9s ease-out both}
.hero .lead{animation:rise .9s ease-out .15s both}
.hero .actions{animation:rise .9s ease-out .3s both}
.js .lesson>*{transition:opacity .7s ease-out,transform .7s ease-out}
.js .lesson>*:not(.seen){opacity:0;transform:translateY(18px)}
.js .figure:not(.playing) svg *{animation-play-state:paused!important}
@media(max-width:640px){body{font-size:16px}table{font-size:13px}th,td{padding:6px 8px 6px 0}.fig{min-height:440px}.figure svg{min-width:600px}}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  .hero h1,.hero .lead,.hero .actions{animation:none}
  .js .lesson>*,.js .lesson>*:not(.seen){opacity:1;transform:none;transition:none}
  .route li.just-done .n{animation:none}
  .btn,.next,.next span{transition:none}
}
</style>
</head>
<body>
<script>document.documentElement.classList.add("js");</script>
<div class="progress" aria-hidden="true"></div>
<header class="band">
  <div class="hero">
    <h1>Working with coding agents</h1>
    <p class="lead">A short course on using Claude Code, Codex and OpenCode well. Eight quick lessons, about
      15 minutes of reading in all.</p>
    <div class="actions">
      <a class="btn primary" href="#lesson-1">Start with Lesson 1 <span aria-hidden="true">↓</span></a>
      <a class="btn" href="{{LAB_REPO}}">Practice project on GitHub</a>
      <a class="btn" href="{{COURSE_REPO}}">Course source</a>
    </div>
    <div class="fig" id="loop" role="img" aria-label="The agent loop: you ask, then the agent reads your files, changes the code, runs the tests and reads the result, going round until the check passes, and then it tells you it is done."><svg></svg></div>
  </div>
</header>
<nav class="route" aria-label="Lessons"><ol>
{{ROUTE}}
</ol></nav>
<main>
{{SECTIONS}}
</main>
<footer class="band">
  <p>Checked against Claude Code 2.1, Codex CLI 0.176 and OpenCode 2.5 in December 2026.</p>
  <p><a href="{{LAB_REPO}}">Practice project</a> · <a href="{{COURSE_REPO}}">Course source on GitHub</a> ·
    The practice project is teaching code, not for clinical use.</p>
</footer>
<script>
{
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // The agent loop at the top.
  const box = document.getElementById("loop");
  const svg = box.querySelector("svg");
  const stations = ["Reads your files", "Changes the code", "Runs the tests", "Reads the result"];
  const point = (cx, cy, r, deg) => [cx + r * Math.cos(deg * Math.PI / 180), cy + r * Math.sin(deg * Math.PI / 180)];
  const draw = () => {
    const W = svg.clientWidth;
    const H = svg.clientHeight;
    if (!W || !H) return;
    const narrow = W < 560;
    const cx = W / 2;
    const cy = narrow ? H * 0.5 : H * 0.52;
    const r = narrow ? Math.min(W * 0.3, H * 0.27) : Math.min(W * 0.17, H * 0.36);
    const pillW = Math.min(158, W * 0.4);
    const ring = `M ${cx} ${cy - r} A ${r} ${r} 0 1 1 ${cx - 0.01} ${cy - r}`;
    let s = `<defs><marker id="tip" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#8fd3ff"/></marker><marker id="tipPink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#ff5c8a"/></marker></defs>`;
    s += `<path d="${ring}" fill="none" stroke="#8fd3ff" stroke-width="3" stroke-opacity=".7"/>`;
    for (const deg of [-45, 45, 135, 225]) {
      const [x, y] = point(cx, cy, r, deg);
      s += `<path d="M -6 -6 L 6 0 L -6 6 z" fill="#8fd3ff" transform="translate(${x} ${y}) rotate(${deg + 90})"/>`;
    }
    stations.forEach((label, i) => {
      const [x, y] = point(cx, cy, r, -90 + i * 90);
      s += `<rect x="${x - pillW / 2}" y="${y - 19}" width="${pillW}" height="38" rx="19" fill="#0f3152" stroke="#8fd3ff" stroke-width="1.5"/>`;
      s += `<text x="${x}" y="${y + 5}" text-anchor="middle">${label}</text>`;
    });
    if (narrow) {
      s += `<text x="${cx}" y="${cy - r - 58}" text-anchor="middle">You ask</text>`;
      s += `<path d="M ${cx} ${cy - r - 50} L ${cx} ${cy - r - 23}" stroke="#8fd3ff" stroke-width="2.5" marker-end="url(#tip)"/>`;
      const [lx, ly] = point(cx, cy, r, 180);
      s += `<path d="M ${lx} ${ly + 21} C ${lx} ${cy + r + 30}, ${cx - 40} ${cy + r + 40}, ${cx - 6} ${cy + r + 56}" fill="none" stroke="#ff5c8a" stroke-width="2.5" marker-end="url(#tipPink)"/>`;
      s += `<text x="${cx + 4}" y="${cy + r + 62}">Done? It tells you</text>`;
    } else {
      const [tx, ty] = point(cx, cy, r, -90);
      s += `<text x="${cx - r - 210}" y="${ty - 34}">You ask</text>`;
      s += `<path d="M ${cx - r - 140} ${ty - 38} C ${cx - r - 60} ${ty - 38}, ${tx - pillW / 2 - 40} ${ty}, ${tx - pillW / 2 - 6} ${ty}" fill="none" stroke="#8fd3ff" stroke-width="2.5" marker-end="url(#tip)"/>`;
      const [lx, ly] = point(cx, cy, r, 180);
      s += `<path d="M ${lx - pillW / 2} ${ly + 6} C ${lx - pillW / 2 - 60} ${ly + 40}, ${cx - r - 150} ${cy + r - 10}, ${cx - r - 160} ${cy + r + 10}" fill="none" stroke="#ff5c8a" stroke-width="2.5" marker-end="url(#tipPink)"/>`;
      s += `<text x="${cx - r - 300}" y="${cy + r + 36}">Done? It tells you</text>`;
      const [rx, ry] = point(cx, cy, r, 0);
      s += `<text x="${rx + pillW / 2 + 22}" y="${ry - 6}" class="soft">goes round until</text>`;
      s += `<text x="${rx + pillW / 2 + 22}" y="${ry + 14}" class="soft">the check passes</text>`;
    }
    const [mx, my] = point(cx, cy, r, -45);
    s += `<circle r="8" fill="#ff5c8a" stroke="#0a2540" stroke-width="3" cx="${still ? mx : 0}" cy="${still ? my : 0}">`;
    if (!still) s += `<animateMotion dur="7s" repeatCount="indefinite" path="${ring}"/>`;
    s += `</circle>`;
    svg.innerHTML = s;
  };
  new ResizeObserver(draw).observe(svg);

  // Copy buttons on code blocks.
  for (const pre of document.querySelectorAll("pre")) {
    const button = document.createElement("button");
    button.className = "copy";
    button.type = "button";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(pre.querySelector("code").textContent);
        button.textContent = "Copied";
      } catch (error) {
        button.textContent = "Select and copy";
      }
      setTimeout(() => { button.textContent = "Copy"; }, 1600);
    });
    pre.appendChild(button);
  }

  // On a narrow screen a wide figure scrolls sideways; say so until the reader does it.
  for (const scroller of document.querySelectorAll(".fig-scroll")) {
    const hint = document.createElement("p");
    hint.className = "swipe";
    hint.textContent = "Swipe sideways to see all of it →";
    scroller.after(hint);
    let swiped = false;
    const check = () => { hint.hidden = swiped || scroller.scrollWidth <= scroller.clientWidth + 2; };
    scroller.addEventListener("scroll", () => { if (scroller.scrollLeft > 24) { swiped = true; check(); } }, { passive: true });
    new ResizeObserver(check).observe(scroller);
  }

  const watch = (targets, onChange, options) => {
    if (!("IntersectionObserver" in window)) {
      targets.forEach(target => onChange(target, true));
      return;
    }
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => onChange(entry.target, entry.isIntersecting, observer));
    }, options);
    targets.forEach(target => observer.observe(target));
  };

  // Paragraphs, code and figures rise into place as they arrive.
  watch(document.querySelectorAll(".lesson > *"), (el, visible, observer) => {
    if (!visible) return;
    el.classList.add("seen");
    if (observer) observer.unobserve(el);
  }, { rootMargin: "0px 0px -6% 0px" });

  // Figures play only while on screen, and start from the beginning the first time they appear.
  watch(document.querySelectorAll(".figure"), (fig, visible) => fig.classList.toggle("playing", visible),
        { threshold: 0.3 });

  // Reading progress along the top edge.
  const bar = document.querySelector(".progress");
  let queued = false;
  const update = () => {
    queued = false;
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.transform = `scaleX(${max > 0 ? Math.min(1, scrollY / max) : 0})`;
  };
  addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
  update();

  // The lesson strip shows where you are, and ticks off lessons you have read to the end.
  const links = new Map([...document.querySelectorAll(".route a")].map(a => [a.getAttribute("href").slice(1), a]));
  const strip = document.querySelector(".route ol");
  watch(document.querySelectorAll("main section"), (section, visible) => {
    if (!visible) return;
    links.forEach(a => { a.classList.remove("current"); a.removeAttribute("aria-current"); });
    const link = links.get(section.id);
    if (!link) return;
    link.classList.add("current");
    link.setAttribute("aria-current", "location");
    const item = link.parentElement;
    if (strip.scrollWidth > strip.clientWidth) {
      strip.scrollTo({ left: item.offsetLeft - strip.clientWidth / 2 + item.clientWidth / 2, behavior: still ? "auto" : "smooth" });
    }
  }, { rootMargin: "-45% 0px -50% 0px" });

  const KEY = "coding-agents-course:read";
  let read = [];
  try { read = JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (error) { read = []; }
  const tick = (number, fresh) => {
    const item = document.querySelector(`.route li[data-lesson="${number}"]`);
    if (!item || item.classList.contains("done")) return;
    item.classList.add("done");
    item.querySelector(".n").setAttribute("aria-label", `Lesson ${number}, read`);
    if (fresh) {
      item.classList.add("just-done");
      setTimeout(() => item.classList.remove("just-done"), 800);
    }
  };
  read.forEach(number => tick(number, false));
  // A lesson counts as read when its end stays on screen for a moment, not when you scroll past it.
  const timers = new Map();
  watch(document.querySelectorAll(".end"), (end, visible) => {
    const number = Number(end.dataset.lesson);
    clearTimeout(timers.get(number));
    if (!visible || read.includes(number)) return;
    timers.set(number, setTimeout(() => {
      if (read.includes(number)) return;
      read.push(number);
      try { localStorage.setItem(KEY, JSON.stringify(read)); } catch (error) { /* private mode: fine */ }
      tick(number, true);
    }, 1200));
  });
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
