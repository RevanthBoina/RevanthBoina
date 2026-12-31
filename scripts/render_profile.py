#!/usr/bin/env python3
"""
Render Revanth Boina's hybrid GitHub profile cards as crisp, flat Blueprint Blue
animated SVGs into assets/.

Hybrid Design (minimal / zero gradients):
1. Top Headline & Overall Contributions (inspired by AVIVASHISHTA29):
   - hero.svg      : Editorial Instrument Serif headline + live terminal summary
   - heatmap.svg   : "Every day, in blue" 53-week contribution graph
   - activity.svg  : Overall 12-month contributions bar chart, streaks & langs
2. Modular Engineering Showcase (inspired by ASHISHisnotaCODER):
   - profile-card.svg      : 4 flat-blue progress rings, skills, experience & honors
   - projects-showcase.svg : 2x3 project grid + certifications card
   - community-banner.svg  : President, Unstop Igniters Club + 6 impact pills
   - footer-quote.svg      : Vision, status, connect strip & motto

Every font is an embedded SIL OFL 1.1 subset WOFF so SVGs render identically
inside GitHub <img> tags with zero external requests or JavaScript.
"""
import base64
import datetime
import json
import math
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "github-stats.json")
OUT = os.path.join(ROOT, "assets")
FONTS = os.path.join(ROOT, "fonts")

# ---- Flat Blueprint Blue Theme (zero flashy gradients) ----------------------
BG = "#0A101A"          # deep slate-navy canvas
PANEL = "#0F1726"       # crisp flat inner card
PANEL_ALT = "#131F33"   # slightly elevated solid surface
BORDER = "#1F3554"      # solid muted blue hairline
BLUE = "#3B82F6"        # primary royal blue accent
BLUE_DEEP = "#1D4ED8"   # deep solid cobalt
BLUE_SOFT = "#60A5FA"   # readable sky-blue accent text
ICE = "#93C5FD"         # light ice-blue highlight
TEXT = "#F1F5F9"        # primary white-slate text
TEXT_BODY = "#CBD5E1"   # crisp body copy
MUTED = "#94A3B8"       # muted metadata
DARK_INK = "#071120"    # text on solid blue pill

W = 900
SERIF = "'Instrument Serif', Georgia, serif"
SANS = "Geist, 'Segoe UI', system-ui, -apple-system, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "serif": ("Instrument Serif", "normal", 400, "serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "serif-italic.woff"),
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "sans-b": ("Geist", "normal", 600, "geist-600.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes pop{0%{opacity:0;transform:scale(.4)}75%{opacity:1;transform:scale(1.08)}100%{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.28}}
.r{opacity:0;animation:rise .65s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .6s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .7s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .32s ease-out both}
.live{animation:pulse 1.9s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.r,.f,.g,.p,.live{animation:none!important;opacity:1!important;transform:none!important}}
"""

# Flat blue heatmap ramp (no gradients)
HEAT = ["#142033", "#183761", "#1E4F8E", "#2563EB", "#60A5FA"]


def font_face(keys):
    out = []
    for k in keys:
        fam, style, weight, fn = FONT_FILES[k]
        with open(os.path.join(FONTS, fn), "rb") as fp:
            b64 = base64.b64encode(fp.read()).decode("ascii")
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
        )
    return "".join(out)


def svg_wrap(w, h, body, fonts, label):
    css = font_face(fonts) + BASE_CSS
    if os.environ.get("STATIC"):
        css += ".r,.f,.g,.p,.live{animation:none!important;opacity:1!important;transform:none!important}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
        f"<style>{css}</style>{body}</svg>"
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote assets/{name} ({len(content) // 1024} KB)")


def d(delay):
    return f'style="animation-delay:{delay:.2f}s"'


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur] if cur else lines


def text_lines(x, y, lines, lh, attrs):
    return "".join(
        f'<text x="{x}" y="{y + i * lh}" {attrs}>{escape(ln)}</text>'
        for i, ln in enumerate(lines)
    )


def ring_svg(cx, cy, r, pct, value, label, sub, delay):
    circ = 2 * math.pi * r
    dash = circ * pct
    anim = (
        ""
        if os.environ.get("STATIC")
        else f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" begin="{delay:.2f}s" dur="0.85s" fill="freeze"/>'
    )
    return f"""
    <g transform="translate({cx} {cy})">
      <circle cx="0" cy="0" r="{r}" fill="{PANEL}" stroke="{BORDER}" stroke-width="5"/>
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="{BLUE}" stroke-width="5"
              stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90)">
        {anim}
      </circle>
      <text x="0" y="6" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="18" fill="{TEXT}">{escape(value)}</text>
      <text x="0" y="{r + 22}" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="11.5" fill="{TEXT_BODY}">{escape(label)}</text>
      <text x="0" y="{r + 38}" text-anchor="middle" font-family="{MONO}" font-size="9.5" fill="{MUTED}">{escape(sub)}</text>
    </g>"""


# ---- 1. Divider -------------------------------------------------------------
def divider():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 20" width="{W}" height="20" role="presentation">
  <line x1="20" y1="10" x2="432" y2="10" stroke="{BORDER}" stroke-width="1"/>
  <rect x="446" y="6" width="8" height="8" rx="1.5" fill="{BLUE}" transform="rotate(45 450 10)"/>
  <line x1="468" y1="10" x2="880" y2="10" stroke="{BORDER}" stroke-width="1"/>
</svg>"""
    write("divider.svg", svg)


# ---- 2. Editorial Headline Hero (AVIVASHISHTA29-inspired, flat blue) --------
def hero(stats):
    h = 372
    contribs = f"{stats['total_contributions']:,}"
    repos_n = stats["repos"]["public_repos"]

    term_rows = [
        ("role", "AI Cloud Engineer  |  SRM-AP"),
        ("focus", "Agentic AI  |  Cloud  |  Rust/WASM"),
        ("flagship", "ANIOb (55+ cmds  |  1,300+ tests)"),
        ("lead", "Unstop Igniters (1,400+ members)"),
        ("github", f"{contribs} contribs  |  {repos_n} public repos"),
        ("honors", "Top 10 Unstop  |  Top 3 Samsung AI"),
    ]
    term_svg = []
    for i, (k, v) in enumerate(term_rows):
        y = 112 + i * 30
        term_svg.append(
            f'<g class="f" {d(0.28 + i * 0.08)}>'
            f'<text x="518" y="{y}" font-family="{MONO}" font-size="11" fill="{BLUE_SOFT}">{escape(k.ljust(9))}</text>'
            f'<text x="592" y="{y}" font-family="{MONO}" font-size="11" fill="{TEXT_BODY}">{escape(v)}</text></g>'
        )

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<rect x="44" y="0" width="84" height="4" rx="2" fill="{BLUE}"/>

<!-- Eyebrow -->
<g class="f" {d(0)}>
  <rect class="live" x="44" y="44" width="8" height="8" rx="1.5" fill="{BLUE}"/>
  <text x="62" y="52" font-family="{MONO}" font-size="11" letter-spacing="1.1" fill="{ICE}">AI CLOUD ENGINEER  &#183;  SRM UNIVERSITY-AP</text>
</g>

<!-- Editorial Serif Headline (AVIVASHISHTA29-inspired) -->
<text class="r" {d(0.1)} x="42" y="156" font-family="{SERIF}" font-size="96" letter-spacing="-2" fill="{TEXT}">Revanth</text>
<text class="r" {d(0.2)} x="42" y="246" font-family="{SERIF}" font-style="italic" font-size="98" letter-spacing="-2" fill="{BLUE_SOFT}">Boina</text>

<!-- Summary -->
<g class="r" {d(0.32)}>
  {text_lines(44, 290, [
      "Building open-source AI agents, practical automation tools,",
      "and cloud-native apps. Leading 1,400+ student builders."
  ], 24, f'font-family="{SANS}" font-size="15.5" fill="{TEXT_BODY}"')}
</g>

<g class="f" {d(0.5)}>
  <text x="44" y="346" font-family="{MONO}" font-size="11.5" fill="{ICE}">github.com/RevanthBoina</text>
  <text x="218" y="346" font-family="{MONO}" font-size="12" fill="{BLUE_SOFT}">&#8599;</text>
</g>

<!-- Right Side: Flat Blueprint Terminal Card -->
<g transform="translate(0 0)">
  <rect x="494" y="38" width="362" height="296" rx="12" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.2"/>
  <line x1="494" y1="74" x2="856" y2="74" stroke="{BORDER}" stroke-width="1"/>
  <circle cx="514" cy="56" r="4.5" fill="{BLUE}"/>
  <circle cx="530" cy="56" r="4.5" fill="{BLUE_DEEP}"/>
  <circle cx="546" cy="56" r="4.5" fill="#1F3554"/>
  <text x="676" y="60" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">revanth@github:~$ whoami</text>
  {''.join(term_svg)}
  <line x1="514" y1="286" x2="836" y2="286" stroke="{BORDER}" stroke-width="1"/>
  <g class="f" {d(0.82)}>
    <circle class="live" cx="522" cy="310" r="3.5" fill="{BLUE_SOFT}"/>
    <text x="534" y="314" font-family="{MONO}" font-size="10.5" fill="{ICE}">open to AI/Cloud internships &amp; collabs</text>
    <rect x="820" y="303" width="7" height="13" fill="{BLUE_SOFT}">
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>
  </g>
</g>
"""
    write(
        "hero.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "mono"],
            "Revanth Boina. AI Cloud Engineer at SRM University-AP. Building open-source AI agents, cloud-native apps, and leading 1,400+ student builders.",
        ),
    )


# ---- 3. Contribution Heatmap ("Every day, in blue") -------------------------
def heatmap(stats):
    days = stats["days"]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7
    cell, step, gx, gy = 12, 15.2, 44, 92
    cells, months, seen = [], [], set()
    for i, day in enumerate(days):
        k = i + lead
        col, row = divmod(k, 7)
        dt = datetime.date.fromisoformat(day["date"])
        if dt.day <= 7 and (dt.year, dt.month) not in seen and row == 0:
            seen.add((dt.year, dt.month))
            months.append((col, dt.strftime("%b")))
        c = day["count"]
        lvl = 0 if c == 0 else (1 if c <= 3 else (2 if c <= 9 else (3 if c <= 20 else 4)))
        delay = 0.25 + col * 0.015 + row * 0.012
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" '
            f'x="{gx + col * step:.1f}" y="{gy + row * step:.1f}" width="{cell}" height="{cell}" rx="2.5" '
            f'fill="{HEAT[lvl]}"><title>{day["date"]}: {c} contribution{"s" if c != 1 else ""}</title></rect>'
        )
    ncols = (len(days) + lead + 6) // 7
    right = gx + ncols * step - 3.2
    labels = "".join(
        f'<text x="{gx + col * step:.1f}" y="{gy + 7 * step + 15:.1f}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{m}</text>'
        for col, m in months if col < ncols - 13
    )
    lx = right - len(HEAT) * 14
    legend = "".join(
        f'<rect x="{lx + i * 14:.1f}" y="{gy + 7 * step + 5:.1f}" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(HEAT)
    )
    h = int(gy + 7 * step + 40)
    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text class="r" {d(0.15)} x="44" y="56" font-family="{SERIF}" font-size="34" fill="{TEXT}">Every day, <tspan font-style="italic" fill="{BLUE_SOFT}">in blue</tspan></text>
<text class="f" {d(0.15)} x="{right:.1f}" y="54" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1.1" fill="{MUTED}">REFRESHED DAILY</text>
{''.join(cells)}
<g class="f" {d(0.9)}>{labels}
<text x="{lx - 8:.1f}" y="{gy + 7 * step + 15:.1f}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">less</text>
{legend}
<text x="{lx + len(HEAT) * 14 + 3:.1f}" y="{gy + 7 * step + 15:.1f}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">more</text></g>
"""
    write(
        "heatmap.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "mono"],
            f'Contribution graph: {stats["total_contributions"]:,} contributions in the last year',
        ),
    )


# ---- 4. Overall Contributions Activity Chart (AVIVASHISHTA29-inspired) ------
def activity(stats):
    h = 334
    monthly = stats["monthly"][-12:]
    best = max(monthly, key=lambda m: m["total"])
    top = max(best["total"], 1)
    x0, x1, base, maxh, gap = 44, 594, 260, 118, 10
    bw = (x1 - x0 - gap * (len(monthly) - 1)) / len(monthly)
    bars = []
    for i, m in enumerate(monthly):
        is_best = m is best and m["total"] > 0
        bh = 4 if m["total"] == 0 else max(8, round(m["total"] / top * maxh))
        x = x0 + i * (bw + gap)
        fill = BLUE_SOFT if is_best else ("#16263F" if m["total"] == 0 else BLUE_DEEP)
        label = datetime.date.fromisoformat(m["month"] + "-01").strftime("%b")
        bars.append(
            f'<rect class="g" style="animation-delay:{0.45 + i * 0.04:.2f}s" x="{x:.1f}" y="{base - bh}" '
            f'width="{bw:.1f}" height="{bh}" rx="3.5" fill="{fill}"><title>{label}: {m["total"]:,}</title></rect>'
            f'<text class="f" style="animation-delay:{0.45 + i * 0.04:.2f}s" x="{x + bw / 2:.1f}" y="{base + 18}" '
            f'text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{label}</text>'
        )
        if is_best:
            bars.append(
                f'<text class="p" style="animation-delay:1.05s" x="{x + bw / 2:.1f}" y="{base - bh - 9}" '
                f'text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{ICE}">{m["total"]:,}</text>'
            )

    # Bottom flat language bar
    top_langs = stats["repos"].get("top_langs", [])
    lang_colors = {
        "TypeScript": "#3B82F6",
        "Python": "#60A5FA",
        "Kotlin": "#93C5FD",
        "Rust": "#1D4ED8",
        "JavaScript": "#2563EB",
        "HTML": "#38BDF8",
        "Dart": "#0EA5E9",
    }
    tot_l = sum(x["count"] for x in top_langs) or 1
    cx = 44
    segs, legend = [], []
    lx = 44
    for lg in top_langs[:6]:
        sw = 550 * (lg["count"] / tot_l)
        col = lang_colors.get(lg["name"], BLUE)
        segs.append(f'<rect x="{cx:.1f}" y="294" width="{max(2, sw):.1f}" height="7" fill="{col}"/>')
        cx += sw
        txt = f'{lg["name"]} ({lg["count"]})'
        legend.append(
            f'<rect x="{lx:.1f}" y="309" width="7" height="7" rx="1.5" fill="{col}"/>'
            f'<text x="{lx + 11:.1f}" y="316" font-family="{MONO}" font-size="9" fill="{TEXT_BODY}">'
            f'{escape(lg["name"])} <tspan fill="{MUTED}">({lg["count"]})</tspan></text>'
        )
        lx += len(txt) * 5.6 + 22

    cur = stats["current_streak"]
    lng = stats["longest_streak"]
    active = stats["active_days"]
    tot_days = stats["total_days"]
    best_d = stats["best_day"]
    repos_n = stats["repos"]["public_repos"]

    kpis = [
        (f'{cur} <tspan font-style="italic">days</tspan>', f"current streak  |  longest {lng}d"),
        (f'{active}<tspan fill="{MUTED}"> / {tot_days}</tspan>', "days with a commit"),
        (f'{best_d["count"]}', f'busiest day ({best_d["date"][5:]})'),
    ]
    side = []
    for i, (big, small) in enumerate(kpis):
        y = 104 + i * 84
        side.append(
            f'<g class="r" {d(0.6 + i * 0.1)}>'
            f'<text x="646" y="{y}" font-family="{SERIF}" font-size="40" fill="{TEXT}">{big}</text>'
            f'<text x="646" y="{y + 21}" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{escape(small)}</text></g>'
        )
        if i < 2:
            side.append(f'<line class="f" {d(0.6)} x1="646" y1="{y + 38}" x2="854" y2="{y + 38}" stroke="{BORDER}" stroke-width="1"/>')

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text class="f" {d(0.2)} x="44" y="48" font-family="{MONO}" font-size="11" letter-spacing="1.1" fill="{MUTED}">LAST 12 MONTHS ON GITHUB  &#183;  {repos_n} PUBLIC REPOS</text>
<text class="r" {d(0.3)} x="42" y="102" font-family="{SERIF}" font-size="52" fill="{TEXT}">{stats["total_contributions"]:,} <tspan font-style="italic" fill="{BLUE_SOFT}">contributions</tspan></text>
{''.join(bars)}
<defs><clipPath id="act-lbar"><rect x="44" y="294" width="550" height="7" rx="3.5"/></clipPath></defs>
<g clip-path="url(#act-lbar)">{''.join(segs)}</g>
{''.join(legend)}
<line x1="622" y1="42" x2="622" y2="{h - 32}" stroke="{BORDER}" stroke-width="1"/>
{''.join(side)}
<text class="f" {d(0.95)} x="646" y="316" font-family="{MONO}" font-size="9.5" fill="{MUTED}">{stats["repos"]["total_stars"]} stars  &#183;  {stats["repos"]["total_forks"]} forks across own repos</text>
"""
    write(
        "activity.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "mono"],
            f'{stats["total_contributions"]:,} contributions in the last year, {cur}-day current streak, {lng}-day longest streak',
        ),
    )


# ---- 5. Modular Profile Snapshot Card (ASHISHisnotaCODER-inspired, flat blue)
def profile_card(stats):
    h = 528
    repos_n = stats["repos"]["public_repos"]
    rings = (
        ring_svg(146, 98, 42, 0.916, "9.16", "CGPA / 10.0", "SRM University-AP", 0.2)
        + ring_svg(348, 98, 42, 0.88, "1.4K+", "Community", "Unstop Igniters", 0.3)
        + ring_svg(550, 98, 42, 0.92, "1.3K+", "Unit Tests", "ANIOb Core", 0.4)
        + ring_svg(752, 98, 42, 0.86, str(repos_n), "Public Repos", "All original", 0.5)
    )

    skills = [
        ("AI & LLM", ["Agentic AI", "RAG", "Pipelines", "Embeddings", "Vector Search", "Hugging Face"]),
        ("ML & DATA", ["Preprocessing", "Feature Eng", "Evaluation", "Ablation Design", "MongoDB", "SQLite"]),
        ("STACK", ["Python", "TypeScript", "Kotlin", "Rust", "React Native", "Playwright"]),
        ("CLOUD", ["Google Cloud", "AWS", "Render", "Lovable Cloud", "LangChain"]),
        ("AI TOOLS", ["Antigravity", "Fireflies AI", "OpenAI Codex", "Arena.ai", "Amazon Q", "Android Studio"]),
    ]

    skill_rows = []
    for r_idx, (cat, items) in enumerate(skills):
        ry = 204 + r_idx * 34
        row = [
            f'<text x="48" y="{ry + 16}" font-family="{MONO}" font-size="10.2" letter-spacing="0.8" fill="{BLUE_SOFT}">{escape(cat)}</text>'
        ]
        px = 148
        for item in items:
            pw = max(62, int(len(item) * 6.9 + 20))
            if px + pw > 856:
                break
            row.append(
                f'<rect x="{px}" y="{ry}" width="{pw}" height="24" rx="6" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>'
                f'<text x="{px + pw / 2:.1f}" y="{ry + 15.5}" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="11" fill="{TEXT_BODY}">{escape(item)}</text>'
            )
            px += pw + 8
        skill_rows.append("".join(row))

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>

{rings}

<line x1="44" y1="184" x2="856" y2="184" stroke="{BORDER}" stroke-width="1"/>

{''.join(skill_rows)}

<!-- Experience & Honors Bottom Strip -->
<g transform="translate(44 394)">
  <rect width="400" height="106" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.1"/>
  <rect x="18" y="18" width="6" height="14" rx="1.5" fill="{BLUE}"/>
  <text x="32" y="29" font-family="{MONO}" font-size="10.2" letter-spacing="0.9" fill="{BLUE_SOFT}">EXPERIENCE</text>
  <text x="382" y="29" text-anchor="end" font-family="{MONO}" font-size="9.8" fill="{MUTED}">May - Jul 2026</text>
  <text x="18" y="54" font-family="{SANS}" font-weight="600" font-size="14" fill="{TEXT}">AI/ML Engineer Intern</text>
  <text x="18" y="72" font-family="{SANS}" font-size="11.5" fill="{TEXT_BODY}">SmartBridge Educational Services x APSCHE</text>
  <text x="18" y="90" font-family="{SANS}" font-size="10.5" fill="{MUTED}">Google Cloud GenAI, foundation models &amp; ML pipelines</text>
</g>

<g transform="translate(456 394)">
  <rect width="400" height="106" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.1"/>
  <rect x="18" y="18" width="6" height="14" rx="1.5" fill="{BLUE_SOFT}"/>
  <text x="32" y="29" font-family="{MONO}" font-size="10.2" letter-spacing="0.9" fill="{BLUE_SOFT}">HONORS &amp; MILESTONES</text>
  <text x="18" y="53" font-family="{SANS}" font-weight="600" font-size="11.8" fill="{TEXT}">&#9656;  All-India Top 10 Campus Ambassador</text>
  <text x="30" y="68" font-family="{MONO}" font-size="9.6" fill="{MUTED}">Unstop 2025-26  |  Selected from 17,339</text>
  <text x="18" y="86" font-family="{SANS}" font-weight="600" font-size="11.8" fill="{TEXT}">&#9656;  All-India Top 3, Samsung Galaxy AI Hunt</text>
  <text x="30" y="99" font-family="{MONO}" font-size="9.6" fill="{MUTED}">2025  |  Among 33,027 participants</text>
</g>
"""
    write(
        "profile-card.svg",
        svg_wrap(
            W, h, body, ["sans", "sans-b", "mono"],
            "Revanth Boina snapshot: 9.16 CGPA, 1,400+ community, 1,300+ unit tests, technical skills, SmartBridge internship and national honors.",
        ),
    )


# ---- 6. Featured Projects Showcase (2x3 Grid, flat blue) --------------------
def projects_showcase():
    h = 472
    cards = [
        (
            "FLAGSHIP AI", "01", True,
            "ANIOb", "Android AI Agent",
            "Open-source agent running multi-step phone tasks via 55+ device commands, 4-tier routing & 1,300+ unit tests.",
            "Kotlin  ·  Compose  ·  LiteRT-LM",
        ),
        (
            "AGENTIC · LIVE", "02", False,
            "AgentJobs", "AI Job Application Copilot",
            "6-stage autonomous pipeline: Greenhouse & Lever discovery, ATS scoring, tailored PDFs & Playwright autofill.",
            "Python  ·  Playwright  ·  SQLite",
        ),
        (
            "CV · LIVE", "03", False,
            "SupplierClarity AI", "E-Commerce Image Upscaler",
            "Real-ESRGAN 2x-4x tiled CPU upscaling with streamed live progress and before/after comparison slider.",
            "TypeScript  ·  Real-ESRGAN  ·  ncnn",
        ),
        (
            "MOBILE STUDIO", "04", False,
            "CloudFree-Compute", "BYO-Kaggle AI Studio",
            "Chat-first mobile AI studio connecting users' own Kaggle API key to run image & video presets privately.",
            "React Native  ·  Expo  ·  TanStack",
        ),
        (
            "RESEARCH · LIVE", "05", False,
            "8086 Smart Compiler", "Rust/WASM Browser Simulator",
            "Zero-backend 8086 two-pass assembler & CPU simulator. Revised research paper currently under review.",
            "Rust  ·  WebAssembly  ·  React",
        ),
    ]

    grid = []
    for idx, (tag, num, featured, title, sub, desc, stack) in enumerate(cards):
        col, row = idx % 3, idx // 3
        tx, ty = 44 + col * 276, 76 + row * 186
        fill = PANEL_ALT if featured else PANEL
        stroke = BLUE if featured else BORDER
        sw = "1.4" if featured else "1.1"
        pill_fill = BLUE if featured else "#16263F"
        pill_txt = DARK_INK if featured else ICE
        pill_stroke = BLUE if featured else "#2B4C7E"
        pw = max(84, int(len(tag) * 7.2 + 18))
        dlines = wrap(desc, 36)
        grid.append(f"""
    <g transform="translate({tx} {ty})">
      <rect width="260" height="170" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
      <rect x="18" y="16" width="{pw}" height="21" rx="10.5" fill="{pill_fill}" stroke="{pill_stroke}" stroke-width="0.9"/>
      <text x="{18 + pw / 2:.1f}" y="30" text-anchor="middle" font-family="{MONO}" font-size="9.2" fill="{pill_txt}">{escape(tag)}</text>
      <text x="242" y="30" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{BLUE_SOFT}">{num}</text>
      <text x="18" y="63" font-family="{SANS}" font-weight="600" font-size="17" fill="{TEXT}">{escape(title)}</text>
      <text x="18" y="81" font-family="{SANS}" font-size="11.8" fill="{ICE}">{escape(sub)}</text>
      {text_lines(18, 105, dlines[:3], 15.5, f'font-family="{SANS}" font-size="11.3" fill="{TEXT_BODY}"')}
      <text x="18" y="155" font-family="{MONO}" font-size="9.6" fill="{BLUE_SOFT}">{escape(stack)}</text>
    </g>""")

    # 6th slot: Certifications & Academics
    grid.append(f"""
    <g transform="translate({44 + 2 * 276} {76 + 186})">
      <rect width="260" height="170" rx="14" fill="#0C1524" stroke="{BLUE}" stroke-opacity="0.7" stroke-width="1.2" stroke-dasharray="5 4"/>
      <text x="18" y="31" font-family="{MONO}" font-size="9.8" letter-spacing="0.8" fill="{BLUE_SOFT}">CERTIFICATIONS &amp; ACADEMICS</text>
      <text x="18" y="59" font-family="{SANS}" font-size="11.5" fill="{TEXT}">&#9656;  MongoDB Associate Dev <tspan fill="{MUTED}">(Jul 26)</tspan></text>
      <text x="18" y="80" font-family="{SANS}" font-size="11.5" fill="{TEXT}">&#9656;  Coursera Adv. Java <tspan fill="{MUTED}">(Jul 26)</tspan></text>
      <text x="18" y="101" font-family="{SANS}" font-size="11.5" fill="{TEXT}">&#9656;  LangChain: Deep Agents <tspan fill="{MUTED}">(Apr 26)</tspan></text>
      <text x="18" y="122" font-family="{SANS}" font-size="11.5" fill="{TEXT}">&#9656;  Finlatics Business Analyst <tspan fill="{MUTED}">(25)</tspan></text>
      <line x1="18" y1="136" x2="242" y2="136" stroke="{BORDER}" stroke-width="1"/>
      <text x="18" y="154" font-family="{MONO}" font-size="9.4" fill="{ICE}">MPC 97.1%  |  SSC 90%  |  CSE 9.16</text>
    </g>""")

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text x="44" y="50" font-family="{SERIF}" font-size="34" fill="{TEXT}">Featured <tspan font-style="italic" fill="{BLUE_SOFT}">projects</tspan></text>
<text x="856" y="48" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="1.1" fill="{MUTED}">AGENTS  &#183;  CLOUD  &#183;  CV  &#183;  RUST</text>
{''.join(grid)}
"""
    write(
        "projects-showcase.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"],
            "Featured projects: ANIOb, AgentJobs, SupplierClarity AI, CloudFree-Compute, and 8086 Smart Compiler.",
        ),
    )


# ---- 7. Leadership & Community Banner ---------------------------------------
def community_banner():
    h = 190
    pills = [
        ("1,400+ Members", 128),
        ("30+ Core Team", 118),
        ("4,000+ Reached", 122),
        ("334 Institutions", 126),
        ("150+ Hackathon Games", 150),
        ("AIESEC Collab", 112),
    ]
    px = 44
    pill_svg = []
    for label, pw in pills:
        pill_svg.append(
            f'<rect x="{px}" y="128" width="{pw}" height="32" rx="16" fill="{PANEL_ALT}" '
            f'stroke="{BLUE}" stroke-opacity="0.6" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="148" text-anchor="middle" font-family="{SANS}" '
            f'font-weight="600" font-size="11.2" fill="{ICE}">{escape(label)}</text>'
        )
        px += pw + 11

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>

<g transform="translate(82 70)">
  <circle cx="0" cy="0" r="32" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.4"/>
  <circle cx="0" cy="-12" r="5" fill="{BLUE_SOFT}"/>
  <circle cx="-12" cy="9" r="4.5" fill="{ICE}"/>
  <circle cx="12" cy="9" r="4.5" fill="{ICE}"/>
  <line x1="0" y1="-7" x2="-10" y2="5" stroke="{BLUE}" stroke-width="1.6"/>
  <line x1="0" y1="-7" x2="10" y2="5" stroke="{BLUE}" stroke-width="1.6"/>
  <line x1="-8" y1="9" x2="8" y2="9" stroke="{BLUE}" stroke-width="1.4"/>
</g>

<text x="134" y="60" font-family="{SERIF}" font-size="30" fill="{TEXT}">President, <tspan font-style="italic" fill="{BLUE_SOFT}">Unstop Igniters Club</tspan></text>
<text x="856" y="56" text-anchor="end" font-family="{MONO}" font-size="10.2" fill="{MUTED}">SEPT 2025 - PRESENT</text>
<text x="134" y="84" font-family="{SANS}" font-size="12.5" fill="{TEXT_BODY}">SRM University-AP  &#183;  Unstop Campus Ambassador (2025-26)  &#183;  #1 EaseLearn AI (Jun 2025).</text>
<text x="134" y="103" font-family="{SANS}" font-size="11.8" fill="{MUTED}">Led 1,300-attendee workshops, Coding in Christmas 2K26, and Oracle HR Director career session.</text>
{''.join(pill_svg)}
"""
    write(
        "community-banner.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"],
            "President, Unstop Igniters Club — 1,400+ members, 30+ team, 4,000+ participants reached.",
        ),
    )


# ---- 8. Footer Card (Vision, Connect & Motto) -------------------------------
def footer_quote():
    h = 326
    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>

<g transform="translate(44 30)">
  <rect width="398" height="118" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.15"/>
  <circle cx="22" cy="26" r="4" fill="{BLUE}"/>
  <text x="34" y="30" font-family="{MONO}" font-size="10.2" letter-spacing="1" fill="{BLUE_SOFT}">VISION &amp; FOCUS</text>
  <text x="20" y="57" font-family="{SANS}" font-size="12.2" fill="{TEXT_BODY}">Building open-source AI agents, cloud-native tools</text>
  <text x="20" y="75" font-family="{SANS}" font-size="12.2" fill="{TEXT_BODY}">and daily automation that save real time at scale.</text>
  <text x="20" y="99" font-family="{SANS}" font-weight="600" font-size="11.5" fill="{ICE}">Also building a startup mindset from the 2024 pitch day.</text>
</g>

<g transform="translate(458 30)">
  <rect width="398" height="118" rx="14" fill="{PANEL}" stroke="{BLUE}" stroke-opacity="0.6" stroke-width="1.15"/>
  <circle cx="22" cy="26" r="4" fill="{BLUE_SOFT}"/>
  <text x="34" y="30" font-family="{MONO}" font-size="10.2" letter-spacing="1" fill="{BLUE_SOFT}">CURRENT STATUS</text>
  <text x="20" y="57" font-family="{SANS}" font-size="12.2" fill="{TEXT_BODY}">Scaling ANIOb, AgentJobs &amp; CloudFree-Compute,</text>
  <text x="20" y="75" font-family="{SANS}" font-size="12.2" fill="{TEXT_BODY}">and preparing the 8086 Smart Compiler paper.</text>
  <rect x="20" y="86" width="338" height="22" rx="11" fill="{PANEL_ALT}" stroke="{BLUE}" stroke-opacity="0.65" stroke-width="0.9"/>
  <circle class="live" cx="34" cy="97" r="3.2" fill="{BLUE_SOFT}"/>
  <text x="45" y="100.5" font-family="{MONO}" font-size="9.6" fill="{ICE}">OPEN TO: AI/Cloud Internships  |  Open Source</text>
</g>

<g transform="translate(44 166)">
  <rect width="260" height="54" rx="12" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>
  <circle cx="28" cy="27" r="13" fill="{PANEL_ALT}" stroke="{BLUE}" stroke-width="1"/>
  <rect x="21.5" y="22.5" width="13" height="9" rx="1.4" fill="none" stroke="{BLUE_SOFT}" stroke-width="1.2"/>
  <path d="M21.8 23.2 L28 28 L34.2 23.2" fill="none" stroke="{BLUE_SOFT}" stroke-width="1.2" stroke-linecap="round"/>
  <text x="50" y="23" font-family="{MONO}" font-size="9.2" letter-spacing="0.8" fill="{BLUE_SOFT}">EMAIL</text>
  <text x="50" y="39" font-family="{SANS}" font-weight="600" font-size="11.5" fill="{TEXT}">revanth_boina@srmap.edu.in</text>
</g>

<g transform="translate(320 166)">
  <rect width="260" height="54" rx="12" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>
  <circle cx="28" cy="27" r="13" fill="{PANEL_ALT}" stroke="{BLUE}" stroke-width="1"/>
  <text x="28" y="31" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="11" fill="{BLUE_SOFT}">in</text>
  <text x="50" y="23" font-family="{MONO}" font-size="9.2" letter-spacing="0.8" fill="{BLUE_SOFT}">LINKEDIN</text>
  <text x="50" y="39" font-family="{SANS}" font-weight="600" font-size="12" fill="{TEXT}">in/revanth-boina</text>
</g>

<g transform="translate(596 166)">
  <rect width="260" height="54" rx="12" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>
  <circle cx="28" cy="27" r="13" fill="{PANEL_ALT}" stroke="{BLUE}" stroke-width="1"/>
  <text x="28" y="31" text-anchor="middle" font-family="{MONO}" font-size="10.2" fill="{BLUE_SOFT}">&lt;/&gt;</text>
  <text x="50" y="23" font-family="{MONO}" font-size="9.2" letter-spacing="0.8" fill="{BLUE_SOFT}">GITHUB</text>
  <text x="50" y="39" font-family="{SANS}" font-weight="600" font-size="12" fill="{TEXT}">github.com/RevanthBoina</text>
</g>

<line x1="60" y1="240" x2="840" y2="240" stroke="{BORDER}" stroke-width="1"/>

<text x="450" y="280" text-anchor="middle" font-family="{SERIF}" font-size="34" fill="{TEXT}">"Build. <tspan font-style="italic" fill="{BLUE_SOFT}">Automate.</tspan> Lead. Repeat."</text>
<text x="450" y="305" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{MUTED}">
  <tspan fill="{BLUE_SOFT}">$ exit</tspan>  |  B.Tech CSE (2024-2028)  |  SRM University-AP  |  Unstop Igniters Club
</text>
"""
    write(
        "footer-quote.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"],
            "Vision, Status, Connect and motto Build. Automate. Lead. Repeat. — Revanth Boina",
        ),
    )


if __name__ == "__main__":
    stats = json.load(open(DATA, encoding="utf-8"))
    divider()
    hero(stats)
    heatmap(stats)
    activity(stats)
    profile_card(stats)
    projects_showcase()
    community_banner()
    footer_quote()
