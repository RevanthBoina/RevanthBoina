#!/usr/bin/env python3
"""
Render Revanth Boina's hybrid GitHub profile cards as clean, flat Blueprint Blue
animated SVGs into assets/.

Minimal text, generous whitespace, larger readable typography, zero heavy
gradients. Combines:
- AVIVASHISHTA29-inspired editorial hero (with shaded ASCII portrait) and
  overall GitHub contributions graph + 12-month bar chart
- ASHISHisnotaCODER-inspired modular cards (snapshot rings, 2x3 project grid,
  Unstop Igniters banner, and connect footer)

All fonts are embedded SIL OFL 1.1 subset WOFFs (zero external requests / JS).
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
PORTRAIT_JSON = os.path.join(ROOT, "data", "portrait-ascii.json")
OUT = os.path.join(ROOT, "assets")
FONTS = os.path.join(ROOT, "fonts")

# ---- Flat Blueprint Blue Theme (zero gradients) -----------------------------
BG = "#0A101A"          # slate-navy canvas
PANEL = "#0F1726"       # crisp flat inner card
PANEL_ALT = "#142034"   # slightly elevated solid card
PORTRAIT_BG = "#EDF2FA" # cool light paper frame so shaded ASCII reads richly
PORTRAIT_INK = "#06101F"# crisp deep navy-black for high-visibility ASCII shades
BORDER = "#1F3554"      # solid muted blue hairline
BLUE = "#3B82F6"        # primary royal blue
BLUE_DEEP = "#1D4ED8"   # solid deep cobalt
BLUE_SOFT = "#60A5FA"   # readable sky-blue accent
ICE = "#93C5FD"         # light ice-blue accent
TEXT = "#F1F5F9"        # primary white-slate
TEXT_BODY = "#CBD5E1"   # crisp body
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
.f{opacity:0;animation:fade .55s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .7s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .32s ease-out both}
.live{animation:pulse 1.9s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.r,.f,.g,.p,.live{animation:none!important;opacity:1!important;transform:none!important}}
"""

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


def ring_svg(cx, cy, r, pct, value, label, delay):
    circ = 2 * math.pi * r
    dash = circ * pct
    anim = (
        ""
        if os.environ.get("STATIC")
        else f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" begin="{delay:.2f}s" dur="0.85s" fill="freeze"/>'
    )
    return f"""
    <g transform="translate({cx} {cy})">
      <circle cx="0" cy="0" r="{r}" fill="{PANEL}" stroke="{BORDER}" stroke-width="5.5"/>
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="{BLUE}" stroke-width="5.5"
              stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90)">
        {anim}
      </circle>
      <text x="0" y="7" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="22" fill="{TEXT}">{escape(value)}</text>
      <text x="0" y="{r + 26}" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="13.5" fill="{TEXT_BODY}">{escape(label)}</text>
    </g>"""


# ---- 1. Divider -------------------------------------------------------------
def divider():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 20" width="{W}" height="20" role="presentation">
  <line x1="20" y1="10" x2="432" y2="10" stroke="{BORDER}" stroke-width="1"/>
  <rect x="446" y="6" width="8" height="8" rx="1.5" fill="{BLUE}" transform="rotate(45 450 10)"/>
  <line x1="468" y1="10" x2="880" y2="10" stroke="{BORDER}" stroke-width="1"/>
</svg>"""
    write("divider.svg", svg)


# ---- 2. Editorial Headline Hero + Shaded ASCII Portrait ---------------------
def hero(stats):
    h = 420
    pdata = json.load(open(PORTRAIT_JSON, encoding="utf-8"))
    plines = pdata["lines"]
    nrows = len(plines)

    # Framed cool-paper well so shaded dark-ink ASCII looks razor-sharp & faithful
    well_x, well_y, well_w, well_h = 508, 28, 364, 364
    pad = 16
    art_w = well_w - pad * 2
    art_h = well_h - pad * 2 - 22
    cell_h = art_h / nrows
    font_sz = cell_h * 0.96

    ascii_rows = []
    for i, line in enumerate(plines):
        y = well_y + 24 + pad * 0.4 + cell_h * (i + 0.86)
        ascii_rows.append(
            f'<text class="f" style="animation-delay:{0.18 + i * 0.015:.3f}s;animation-duration:.28s" '
            f'xml:space="preserve" x="{well_x + pad}" y="{y:.2f}" fill="{PORTRAIT_INK}" '
            f'font-weight="600" font-size="{font_sz:.2f}" textLength="{art_w}" lengthAdjust="spacing">{escape(line)}</text>'
        )

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<rect x="44" y="0" width="84" height="4" rx="2" fill="{BLUE}"/>

<!-- Eyebrow -->
<g class="f" {d(0)}>
  <rect class="live" x="44" y="54" width="9" height="9" rx="1.5" fill="{BLUE}"/>
  <text x="64" y="63" font-family="{MONO}" font-size="13" letter-spacing="0.8" fill="{ICE}">AI CLOUD ENGINEER</text>
</g>

<!-- Big Editorial Name -->
<text class="r" {d(0.1)} x="42" y="176" font-family="{SERIF}" font-size="108" letter-spacing="-2.2" fill="{TEXT}">Revanth</text>
<text class="r" {d(0.2)} x="42" y="272" font-family="{SERIF}" font-style="italic" font-size="108" letter-spacing="-2.2" fill="{BLUE_SOFT}">Boina</text>

<!-- Minimal One-Line Tagline -->
<text class="r" {d(0.32)} x="44" y="324" font-family="{SANS}" font-size="18" fill="{TEXT_BODY}">AI agents, cloud apps &amp; open source.</text>

<!-- Link -->
<g class="f" {d(0.45)}>
  <text x="44" y="370" font-family="{MONO}" font-size="13.5" fill="{ICE}">github.com/RevanthBoina</text>
  <text x="252" y="370" font-family="{MONO}" font-size="14" fill="{BLUE_SOFT}">&#8599;</text>
</g>

<!-- Shaded ASCII Portrait Frame (cool light paper well inside flat blue card) -->
<rect x="{well_x}" y="{well_y}" width="{well_w}" height="{well_h}" rx="14" fill="{PORTRAIT_BG}" stroke="{BLUE}" stroke-width="1.5"/>
<line x1="{well_x}" y1="{well_y + 28}" x2="{well_x + well_w}" y2="{well_y + 28}" stroke="#CBD7E8" stroke-width="1"/>
<circle cx="{well_x + 18}" cy="{well_y + 14}" r="4" fill="{BLUE}"/>
<circle cx="{well_x + 32}" cy="{well_y + 14}" r="4" fill="{BLUE_DEEP}"/>
<text x="{well_x + well_w / 2:.1f}" y="{well_y + 18}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#475569">./portrait.sh</text>
<g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
  {''.join(ascii_rows)}
</g>
"""
    write(
        "hero.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "mono"],
            "Revanth Boina — AI Cloud Engineer. AI agents, cloud apps & open source.",
        ),
    )


# ---- 3. Contribution Heatmap ("Every day, in blue") -------------------------
def heatmap(stats):
    days = stats["days"][-300:]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7
    cell, step, gx, gy = 15, 18.4, 44, 92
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
        delay = 0.25 + col * 0.016 + row * 0.01
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" '
            f'x="{gx + col * step:.1f}" y="{gy + row * step:.1f}" width="{cell}" height="{cell}" rx="3" '
            f'fill="{HEAT[lvl]}"><title>{day["date"]}: {c}</title></rect>'
        )
    ncols = (len(days) + lead + 6) // 7
    right = gx + ncols * step - 3.4
    labels = "".join(
        f'<text x="{gx + col * step:.1f}" y="{gy + 7 * step + 18:.1f}" font-family="{MONO}" font-size="12" fill="{MUTED}">{m}</text>'
        for col, m in months if col < ncols - 12
    )
    lx = right - len(HEAT) * 15
    legend = "".join(
        f'<rect x="{lx + i * 15:.1f}" y="{gy + 7 * step + 7:.1f}" width="12" height="12" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(HEAT)
    )
    h = int(gy + 7 * step + 44)
    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text class="r" {d(0.15)} x="44" y="58" font-family="{SERIF}" font-size="38" fill="{TEXT}">Every day, <tspan font-style="italic" fill="{BLUE_SOFT}">in blue</tspan></text>
<text class="f" {d(0.15)} x="{right:.1f}" y="54" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="0.8" fill="{MUTED}">LAST 300 DAYS</text>
{''.join(cells)}
<g class="f" {d(0.85)}>{labels}
<text x="{lx - 8:.1f}" y="{gy + 7 * step + 18:.1f}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{MUTED}">less</text>
{legend}
<text x="{lx + len(HEAT) * 15 + 4:.1f}" y="{gy + 7 * step + 18:.1f}" font-family="{MONO}" font-size="11.5" fill="{MUTED}">more</text></g>
"""
    write(
        "heatmap.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "mono"],
            f'Contribution graph: {stats["total_contributions"]:,} contributions',
        ),
    )


# ---- 4. Overall Contributions Activity Chart (clean, minimal, large type) ---
def activity(stats):
    h = 330
    monthly = stats["monthly"][-12:]
    best = max(monthly, key=lambda m: m["total"])
    top = max(best["total"], 1)
    x0, x1, base, maxh, gap = 44, 590, 266, 128, 10
    bw = (x1 - x0 - gap * (len(monthly) - 1)) / len(monthly)
    bars = []
    for i, m in enumerate(monthly):
        is_best = m is best and m["total"] > 0
        bh = 5 if m["total"] == 0 else max(10, round(m["total"] / top * maxh))
        x = x0 + i * (bw + gap)
        fill = BLUE_SOFT if is_best else ("#16263F" if m["total"] == 0 else BLUE_DEEP)
        label = datetime.date.fromisoformat(m["month"] + "-01").strftime("%b")
        bars.append(
            f'<rect class="g" style="animation-delay:{0.4 + i * 0.04:.2f}s" x="{x:.1f}" y="{base - bh}" '
            f'width="{bw:.1f}" height="{bh}" rx="4" fill="{fill}"><title>{label}: {m["total"]:,}</title></rect>'
            f'<text class="f" style="animation-delay:{0.4 + i * 0.04:.2f}s" x="{x + bw / 2:.1f}" y="{base + 22}" '
            f'text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{label}</text>'
        )
        if is_best:
            bars.append(
                f'<text class="p" style="animation-delay:0.95s" x="{x + bw / 2:.1f}" y="{base - bh - 10}" '
                f'text-anchor="middle" font-family="{MONO}" font-size="12" fill="{ICE}">{m["total"]:,}</text>'
            )

    cur = stats["current_streak"]
    lng = stats["longest_streak"]
    active = stats["active_days"]
    tot_days = stats["total_days"]
    best_d = stats["best_day"]
    repos_n = stats["repos"]["public_repos"]

    kpis = [
        (f'{cur} <tspan font-style="italic">days</tspan>', f"streak (best {lng}d)"),
        (f'{active}<tspan fill="{MUTED}"> / {tot_days}</tspan>', "active days"),
        (f'{best_d["count"]}', "busiest day"),
    ]
    side = []
    for i, (big, small) in enumerate(kpis):
        y = 104 + i * 86
        side.append(
            f'<g class="r" {d(0.55 + i * 0.1)}>'
            f'<text x="646" y="{y}" font-family="{SERIF}" font-size="44" fill="{TEXT}">{big}</text>'
            f'<text x="646" y="{y + 24}" font-family="{SANS}" font-size="14" fill="{MUTED}">{escape(small)}</text></g>'
        )
        if i < 2:
            side.append(f'<line class="f" {d(0.55)} x1="646" y1="{y + 42}" x2="854" y2="{y + 42}" stroke="{BORDER}" stroke-width="1"/>')

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text class="f" {d(0.2)} x="44" y="50" font-family="{MONO}" font-size="12" letter-spacing="0.8" fill="{MUTED}">LAST {tot_days} DAYS  &#183;  {repos_n} REPOS</text>
<text class="r" {d(0.28)} x="42" y="106" font-family="{SERIF}" font-size="56" fill="{TEXT}">{stats["total_contributions"]:,} <tspan font-style="italic" fill="{BLUE_SOFT}">contributions</tspan></text>
{''.join(bars)}
<line x1="622" y1="42" x2="622" y2="{h - 42}" stroke="{BORDER}" stroke-width="1"/>
{''.join(side)}
"""
    write(
        "activity.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "mono"],
            f'{stats["total_contributions"]:,} contributions in the last year, {cur}-day streak, {lng}-day longest',
        ),
    )


# ---- 5. Snapshot Card (4 rings + clean stack pills, zero clutter) -----------
def profile_card(stats):
    h = 336
    repos_n = stats["repos"]["public_repos"]
    rings = (
        ring_svg(146, 94, 44, 0.916, "9.16", "CGPA", 0.2)
        + ring_svg(348, 94, 44, 0.88, "1.4K+", "Community", 0.3)
        + ring_svg(550, 94, 44, 0.92, "1.3K+", "Tests", 0.4)
        + ring_svg(752, 94, 44, 0.86, str(repos_n), "Repos", 0.5)
    )

    skills = [
        ("AI", ["Agentic AI", "RAG", "Embeddings", "Hugging Face", "LangChain"]),
        ("BUILD", ["Python", "TypeScript", "Kotlin", "Rust", "React Native", "Playwright"]),
        ("CLOUD", ["Google Cloud", "AWS", "Render", "MongoDB", "SQLite"]),
    ]
    rows = []
    for i, (cat, items) in enumerate(skills):
        ry = 202 + i * 38
        line = [
            f'<text x="48" y="{ry + 19}" font-family="{MONO}" font-size="12" fill="{BLUE_SOFT}">{escape(cat)}</text>'
        ]
        px = 132
        for item in items:
            pw = max(72, int(len(item) * 8.0 + 24))
            line.append(
                f'<rect x="{px}" y="{ry}" width="{pw}" height="29" rx="7" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>'
                f'<text x="{px + pw / 2:.1f}" y="{ry + 19}" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="13" fill="{TEXT_BODY}">{escape(item)}</text>'
            )
            px += pw + 10
        rows.append("".join(line))

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
{rings}
<line x1="44" y1="180" x2="856" y2="180" stroke="{BORDER}" stroke-width="1"/>
{''.join(rows)}
"""
    write(
        "profile-card.svg",
        svg_wrap(
            W, h, body, ["sans", "sans-b", "mono"],
            "Snapshot: 9.16 CGPA, 1,400+ community, 1,300+ tests, 26 repos and core stack.",
        ),
    )


# ---- 6. Featured Projects 2x3 Grid (short, punchy, big type) ----------------
def projects_showcase():
    h = 448
    cards = [
        ("FLAGSHIP", "01", True, "ANIOb", "Open-source Android AI agent. 55+ commands, 1,300+ tests.", "Kotlin · LiteRT-LM"),
        ("LIVE", "02", False, "AgentJobs", "Autonomous job search, ATS fit & Playwright autofill.", "Python · Playwright"),
        ("LIVE", "03", False, "SupplierClarity AI", "Real-ESRGAN 2x–4x e-commerce image upscaler.", "TS · Real-ESRGAN"),
        ("MOBILE", "04", False, "CloudFree-Compute", "Mobile AI studio running on your own Kaggle GPU.", "React Native · Expo"),
        ("PAPER", "05", False, "8086 Compiler", "Browser-only 8086 assembler & CPU simulator.", "Rust · WASM"),
    ]

    grid = []
    for idx, (tag, num, feat, title, desc, stack) in enumerate(cards):
        col, row = idx % 3, idx // 3
        tx, ty = 44 + col * 276, 80 + row * 172
        fill = PANEL_ALT if feat else PANEL
        stroke = BLUE if feat else BORDER
        pill_bg = BLUE if feat else "#16263F"
        pill_fg = DARK_INK if feat else ICE
        pw = max(68, int(len(tag) * 8.4 + 22))
        dlines = wrap(desc, 29)
        grid.append(f"""
    <g transform="translate({tx} {ty})">
      <rect width="260" height="156" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="{"1.5" if feat else "1.1"}"/>
      <rect x="18" y="16" width="{pw}" height="24" rx="12" fill="{pill_bg}"/>
      <text x="{18 + pw / 2:.1f}" y="32" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{pill_fg}">{escape(tag)}</text>
      <text x="242" y="33" text-anchor="end" font-family="{MONO}" font-size="12" fill="{BLUE_SOFT}">{num}</text>
      <text x="18" y="68" font-family="{SANS}" font-weight="600" font-size="20" fill="{TEXT}">{escape(title)}</text>
      {text_lines(18, 95, dlines[:2], 19, f'font-family="{SANS}" font-size="13.5" fill="{TEXT_BODY}"')}
      <text x="18" y="140" font-family="{MONO}" font-size="11.5" fill="{BLUE_SOFT}">{escape(stack)}</text>
    </g>""")

    grid.append(f"""
    <g transform="translate({44 + 2 * 276} {80 + 172})">
      <rect width="260" height="156" rx="14" fill="#0C1524" stroke="{BLUE}" stroke-opacity="0.7" stroke-width="1.3" stroke-dasharray="5 4"/>
      <text x="18" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="0.8" fill="{BLUE_SOFT}">HONORS &amp; CERTS</text>
      <text x="18" y="66" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; Top 10 Unstop <tspan fill="{MUTED}">(17K)</tspan></text>
      <text x="18" y="90" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; Top 3 Samsung AI <tspan fill="{MUTED}">(33K)</tspan></text>
      <text x="18" y="114" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; MongoDB Assoc. Dev</text>
      <text x="18" y="138" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; LangChain Deep Agents</text>
    </g>""")

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text x="44" y="54" font-family="{SERIF}" font-size="38" fill="{TEXT}">Featured <tspan font-style="italic" fill="{BLUE_SOFT}">projects</tspan></text>
{''.join(grid)}
"""
    write(
        "projects-showcase.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"],
            "Featured projects: ANIOb, AgentJobs, SupplierClarity AI, CloudFree-Compute, and 8086 Compiler.",
        ),
    )


# ---- 7. Community & Leadership Banner (minimal, spacious, crisp) ------------
def community_banner():
    h = 164
    pills = [
        ("1,400+ Members", 148),
        ("4,000+ Reached", 148),
        ("334 Colleges", 136),
        ("30+ Core Team", 142),
    ]
    px = 136
    pill_svg = []
    for label, pw in pills:
        pill_svg.append(
            f'<rect x="{px}" y="102" width="{pw}" height="34" rx="17" fill="{PANEL_ALT}" '
            f'stroke="{BLUE}" stroke-opacity="0.6" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="124" text-anchor="middle" font-family="{SANS}" '
            f'font-weight="600" font-size="13" fill="{ICE}">{escape(label)}</text>'
        )
        px += pw + 14

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<g transform="translate(80 82)">
  <circle cx="0" cy="0" r="34" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>
  <circle cx="0" cy="-12" r="5.5" fill="{BLUE_SOFT}"/>
  <circle cx="-13" cy="10" r="5" fill="{ICE}"/>
  <circle cx="13" cy="10" r="5" fill="{ICE}"/>
  <line x1="0" y1="-6" x2="-10" y2="5" stroke="{BLUE}" stroke-width="1.8"/>
  <line x1="0" y1="-6" x2="10" y2="5" stroke="{BLUE}" stroke-width="1.8"/>
  <line x1="-8" y1="10" x2="8" y2="10" stroke="{BLUE}" stroke-width="1.5"/>
</g>
<text x="136" y="64" font-family="{SERIF}" font-size="34" fill="{TEXT}">President, <tspan font-style="italic" fill="{BLUE_SOFT}">Unstop Igniters Club</tspan></text>
<text x="856" y="60" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">SRM-AP</text>
{''.join(pill_svg)}
"""
    write(
        "community-banner.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "sans-b", "mono"],
            "President, Unstop Igniters Club — 1,400+ members, 4,000+ reached.",
        ),
    )


# ---- 8. Minimal Connect Footer ----------------------------------------------
def footer_quote():
    h = 200
    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>

<text x="450" y="68" text-anchor="middle" font-family="{SERIF}" font-size="40" fill="{TEXT}">"Build. <tspan font-style="italic" fill="{BLUE_SOFT}">Automate.</tspan> Lead. Repeat."</text>

<g transform="translate(450 112)">
  <rect x="-190" y="-16" width="380" height="32" rx="16" fill="{PANEL_ALT}" stroke="{BLUE}" stroke-opacity="0.65" stroke-width="1"/>
  <circle class="live" cx="-168" cy="0" r="4" fill="{BLUE_SOFT}"/>
  <text x="6" y="5" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{ICE}">OPEN TO AI/CLOUD ROLES &amp; COLLABS</text>
</g>

<text x="450" y="166" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{MUTED}">
  revanth_boina@srmap.edu.in  &#183;  B.Tech CSE (2024-2028)
</text>
"""
    write(
        "footer-quote.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "mono"],
            "Build. Automate. Lead. Repeat. Open to AI/Cloud roles and collaborations.",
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
