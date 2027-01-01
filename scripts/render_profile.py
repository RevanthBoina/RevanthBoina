#!/usr/bin/env python3
"""
Render Revanth Boina's hybrid GitHub profile cards as clean, flat Blueprint Blue
animated SVGs into assets/.

Features:
- Flat solid Blueprint Blue palette (minimal / zero heavy gradients)
- Zero CGPA references anywhere
- Rolling last 300 days contribution telemetry + best streak only ("12 days")
- Rich, GitHub-safe CSS + SMIL kinetic animations inspired by famous animated
  profiles (AVIVASHISHTA29, Andrew6rant, Platane/snk):
  * hero.svg             : Sweeping sky-blue specular pass on name, terminal scan
                           reveal over shaded ASCII portrait, blinking cursor
  * heatmap.svg          : Staggered pop-in + continuous radar highlight wave
  * activity.svg         : Growing bars + pulsing peak bar accent
  * profile-card.svg     : 4 rings with smooth orbital signal dots + skill pills
  * title-projects.svg   : Section heading ("Featured projects")
  * proj-*.svg (6 cards) : Individual clickable project cards with sequential
                           spotlight sheen, border focus pulse, and nudging arrow
  * community-banner.svg : Animated signal packets along network emblem edges
  * footer-quote.svg     : Pulsing availability beacon + highlight sweep on motto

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

# ---- Flat Blueprint Blue Theme ----------------------------------------------
BG = "#0A101A"          # slate-navy canvas
PANEL = "#0F1726"       # crisp flat inner card
PANEL_ALT = "#142034"   # slightly elevated solid card
PORTRAIT_BG = "#EDF2FA" # light paper frame so shaded ASCII reads clearly
PORTRAIT_INK = "#06101F"# deep navy-black for sharp ASCII shades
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
@keyframes beacon{0%{opacity:.65;transform:scale(.6)}100%{opacity:0;transform:scale(2.6)}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(2.5px,-2.5px)}}
@keyframes sheen{0%{transform:translateX(-160px) skewX(-18deg);opacity:0}8%{opacity:1}28%{transform:translateX(380px) skewX(-18deg);opacity:1}32%,100%{transform:translateX(380px) skewX(-18deg);opacity:0}}
@keyframes borderHi{0%,28%,100%{stroke:#1F3554}12%{stroke:#60A5FA}}
@keyframes borderHiLead{0%,28%,100%{stroke:#3B82F6}12%{stroke:#93C5FD}}
@keyframes peakBar{0%,100%{fill:#60A5FA}50%{fill:#93C5FD}}
.r{opacity:0;animation:rise .65s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .55s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .7s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .32s ease-out both}
.live{animation:pulse 1.9s ease-in-out infinite}
.ping{transform-box:fill-box;transform-origin:center;animation:beacon 2s ease-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 2.1s ease-in-out infinite}
.sh{animation:sheen 7.5s ease-in-out infinite}
.bh{animation:borderHi 7.5s ease-in-out infinite}
.bhl{animation:borderHiLead 7.5s ease-in-out infinite}
.pb{animation:peakBar 2.8s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.r,.f,.g,.p,.live,.ping,.nu,.sh,.bh,.bhl,.pb{animation:none!important;opacity:1!important;transform:none!important}}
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


def svg_wrap(w, h, body, fonts, label, left=0, right=0, bottom=0):
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    tw, th = w + left + right, h + bottom
    css = font_face(fonts) + BASE_CSS
    if os.environ.get("STATIC"):
        css += (
            ".r,.f,.g,.p,.live,.nu,.pb{animation:none!important;opacity:1!important;transform:none!important}"
            ".ping,.sh{display:none!important}"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {tw:.2f} {th:.2f}" '
        f'width="{tw:.2f}" height="{th:.2f}" role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title><style>{css}</style>{body}</svg>"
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


def ring_svg(cx, cy, r, pct, value, label, delay, dur_orbit=9.5):
    circ = 2 * math.pi * r
    dash = circ * pct
    static = bool(os.environ.get("STATIC"))
    anim = (
        ""
        if static
        else f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" begin="{delay:.2f}s" dur="0.85s" fill="freeze"/>'
    )
    orbit = (
        ""
        if static
        else (
            f'<g><circle cx="0" cy="{-r}" r="3.6" fill="{ICE}"/>'
            f'<animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" '
            f'dur="{dur_orbit:.1f}s" repeatCount="indefinite"/></g>'
        )
    )
    return f"""
    <g transform="translate({cx} {cy})">
      <circle cx="0" cy="0" r="{r}" fill="{PANEL}" stroke="{BORDER}" stroke-width="5.5"/>
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="{BLUE}" stroke-width="5.5"
              stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90)">
        {anim}
      </circle>
      {orbit}
      <text x="0" y="7" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="22" fill="{TEXT}">{escape(value)}</text>
      <text x="0" y="{r + 26}" text-anchor="middle" font-family="{SANS}" font-weight="600" font-size="13.5" fill="{TEXT_BODY}">{escape(label)}</text>
    </g>"""


# ---- 1. Divider -------------------------------------------------------------
def divider():
    static = bool(os.environ.get("STATIC"))
    pulse_line = (
        ""
        if static
        else (
            f'<rect x="20" y="9" width="76" height="2" rx="1" fill="{BLUE_SOFT}" opacity="0.9">'
            f'<animate attributeName="x" values="20;804;20" dur="9s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.85;0;0.85;0" keyTimes="0;0.15;0.5;0.85;1" dur="9s" repeatCount="indefinite"/></rect>'
        )
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 20" width="{W}" height="20" role="presentation">
  <line x1="20" y1="10" x2="432" y2="10" stroke="{BORDER}" stroke-width="1"/>
  <rect x="446" y="6" width="8" height="8" rx="1.5" fill="{BLUE}" transform="rotate(45 450 10)"/>
  <line x1="468" y1="10" x2="880" y2="10" stroke="{BORDER}" stroke-width="1"/>
  {pulse_line}
</svg>"""
    write("divider.svg", svg)


# ---- 2. Editorial Headline Hero + Shaded ASCII Portrait ---------------------
def hero(stats):
    h = 420
    pdata = json.load(open(PORTRAIT_JSON, encoding="utf-8"))
    plines = pdata["lines"]
    nrows = len(plines)
    static = bool(os.environ.get("STATIC"))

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

    scan_bar = (
        ""
        if static
        else (
            f'<rect x="{well_x + 2}" y="{well_y + 30}" width="{well_w - 4}" height="3" fill="{BLUE}" opacity="0">'
            f'<animate attributeName="y" from="{well_y + 30}" to="{well_y + well_h - 6}" begin="0.18s" dur="1.05s" fill="freeze"/>'
            f'<animate attributeName="opacity" values="0;0.75;0.75;0" keyTimes="0;0.05;0.92;1" begin="0.18s" dur="1.05s" fill="freeze"/></rect>'
        )
    )

    shimmer_fill = (
        BLUE_SOFT
        if static
        else "url(#boinaPass)"
    )
    shimmer_def = (
        ""
        if static
        else (
            f'<linearGradient id="boinaPass" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="360" y2="0">'
            f'<stop offset="0" stop-color="{BLUE_SOFT}"/><stop offset=".42" stop-color="{BLUE_SOFT}"/>'
            f'<stop offset=".50" stop-color="#DBEAFE"/><stop offset=".58" stop-color="{BLUE_SOFT}"/>'
            f'<stop offset="1" stop-color="{BLUE_SOFT}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="-360 0;480 0;480 0" '
            f'keyTimes="0;.42;1" dur="6.2s" begin="1.1s" repeatCount="indefinite"/></linearGradient>'
        )
    )

    body = f"""
<defs>{shimmer_def}</defs>
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<rect x="44" y="0" width="84" height="4" rx="2" fill="{BLUE}"/>

<!-- Eyebrow with radar ping -->
<g class="f" {d(0)}>
  <circle class="ping" cx="48.5" cy="58.5" r="5" fill="{BLUE}"/>
  <rect class="live" x="44" y="54" width="9" height="9" rx="1.5" fill="{BLUE}"/>
  <text x="64" y="63" font-family="{MONO}" font-size="13" letter-spacing="0.8" fill="{ICE}">AI CLOUD ENGINEER</text>
</g>

<!-- Big Editorial Name -->
<text class="r" {d(0.1)} x="42" y="176" font-family="{SERIF}" font-size="108" letter-spacing="-2.2" fill="{TEXT}">Revanth</text>
<text class="r" {d(0.2)} x="42" y="272" font-family="{SERIF}" font-style="italic" font-size="108" letter-spacing="-2.2" fill="{shimmer_fill}">Boina</text>

<!-- Minimal One-Line Tagline -->
<text class="r" {d(0.32)} x="44" y="324" font-family="{SANS}" font-size="18" fill="{TEXT_BODY}">AI agents, cloud apps &amp; open source.</text>

<!-- Interactive-cue Link -->
<g class="f" {d(0.45)}>
  <text x="44" y="370" font-family="{MONO}" font-size="13.5" fill="{ICE}">github.com/RevanthBoina</text>
  <text class="nu" x="252" y="370" font-family="{MONO}" font-size="14" fill="{BLUE_SOFT}">&#8599;</text>
</g>

<!-- Shaded ASCII Portrait Frame -->
<rect x="{well_x}" y="{well_y}" width="{well_w}" height="{well_h}" rx="14" fill="{PORTRAIT_BG}" stroke="{BLUE}" stroke-width="1.5"/>
<line x1="{well_x}" y1="{well_y + 28}" x2="{well_x + well_w}" y2="{well_y + 28}" stroke="#CBD7E8" stroke-width="1"/>
<circle cx="{well_x + 18}" cy="{well_y + 14}" r="4" fill="{BLUE}"/>
<circle cx="{well_x + 32}" cy="{well_y + 14}" r="4" fill="{BLUE_DEEP}"/>
<text x="{well_x + well_w / 2:.1f}" y="{well_y + 18}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#475569">./portrait.sh</text>
<g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
  {''.join(ascii_rows)}
</g>
{scan_bar}
"""
    write(
        "hero.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "sans", "mono"],
            "Revanth Boina — AI Cloud Engineer. AI agents, cloud apps & open source.",
        ),
    )


# ---- 3. Contribution Heatmap (Last 300 days + live radar sweep) -------------
def heatmap(stats):
    days = stats["days"][-300:]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7
    cell, step, gx, gy = 15, 18.4, 44, 92
    static = bool(os.environ.get("STATIC"))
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
        delay = 0.22 + col * 0.015 + row * 0.01
        peak_anim = ""
        if not static and lvl >= 3:
            peak_anim = (
                f'<animate attributeName="opacity" values="1;0.68;1" '
                f'begin="{1.2 + (col % 8) * 0.35:.2f}s" dur="3.4s" repeatCount="indefinite"/>'
            )
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" '
            f'x="{gx + col * step:.1f}" y="{gy + row * step:.1f}" width="{cell}" height="{cell}" rx="3" '
            f'fill="{HEAT[lvl]}"><title>{day["date"]}: {c}</title>{peak_anim}</rect>'
        )
    ncols = (len(days) + lead + 6) // 7
    right = gx + ncols * step - 3.4

    # Subtle column radar sweep highlighting active history left -> right
    sweep = (
        ""
        if static
        else (
            f'<rect x="{gx}" y="{gy - 3}" width="36" height="{7 * step + 2:.1f}" rx="4" '
            f'fill="#93C5FD" opacity="0.12">'
            f'<animate attributeName="x" from="{gx - 36}" to="{right + 10:.1f}" dur="6.8s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.14;0.14;0" keyTimes="0;0.08;0.9;1" dur="6.8s" repeatCount="indefinite"/></rect>'
        )
    )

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
<defs><clipPath id="hmap-clip"><rect x="{gx}" y="{gy - 3}" width="{right - gx:.1f}" height="{7 * step + 2:.1f}" rx="4"/></clipPath></defs>
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<text class="r" {d(0.15)} x="44" y="58" font-family="{SERIF}" font-size="38" fill="{TEXT}">Every day, <tspan font-style="italic" fill="{BLUE_SOFT}">in blue</tspan></text>
<text class="f" {d(0.15)} x="{right:.1f}" y="54" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="0.8" fill="{MUTED}">LAST 300 DAYS</text>
{''.join(cells)}
<g clip-path="url(#hmap-clip)">{sweep}</g>
<g class="f" {d(0.85)}>{labels}
<text x="{lx - 8:.1f}" y="{gy + 7 * step + 18:.1f}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{MUTED}">less</text>
{legend}
<text x="{lx + len(HEAT) * 15 + 4:.1f}" y="{gy + 7 * step + 18:.1f}" font-family="{MONO}" font-size="11.5" fill="{MUTED}">more</text></g>
"""
    write(
        "heatmap.svg",
        svg_wrap(
            W, h, body, ["serif", "serif-i", "mono"],
            f'Contribution graph: {stats["total_contributions"]:,} contributions in the last 300 days',
        ),
    )


# ---- 4. Overall Contributions Activity Chart (Best streak only!) ------------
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
        cls = "g pb" if is_best else "g"
        label = datetime.date.fromisoformat(m["month"] + "-01").strftime("%b")
        bars.append(
            f'<rect class="{cls}" style="animation-delay:{0.38 + i * 0.04:.2f}s" x="{x:.1f}" y="{base - bh}" '
            f'width="{bw:.1f}" height="{bh}" rx="4" fill="{fill}"><title>{label}: {m["total"]:,}</title></rect>'
            f'<text class="f" style="animation-delay:{0.38 + i * 0.04:.2f}s" x="{x + bw / 2:.1f}" y="{base + 22}" '
            f'text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{label}</text>'
        )
        if is_best:
            bars.append(
                f'<text class="p" style="animation-delay:0.9s" x="{x + bw / 2:.1f}" y="{base - bh - 10}" '
                f'text-anchor="middle" font-family="{MONO}" font-size="12" fill="{ICE}">{m["total"]:,}</text>'
            )

    lng = stats["longest_streak"]
    active = stats["active_days"]
    tot_days = stats["total_days"]
    best_d = stats["best_day"]
    repos_n = stats["repos"]["public_repos"]

    # Best streak ONLY (replaced current streak per request)
    kpis = [
        (f'Best {lng} <tspan font-style="italic">days</tspan>', "longest streak"),
        (f'{active}<tspan fill="{MUTED}"> / {tot_days}</tspan>', "active days"),
        (f'{best_d["count"]}', "busiest day"),
    ]
    side = []
    for i, (big, small) in enumerate(kpis):
        y = 104 + i * 86
        fsize = "38" if i == 0 else "44"
        side.append(
            f'<g class="r" {d(0.55 + i * 0.1)}>'
            f'<text x="646" y="{y}" font-family="{SERIF}" font-size="{fsize}" fill="{TEXT}">{big}</text>'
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
            f'{stats["total_contributions"]:,} contributions in the last {tot_days} days, Best {lng} days streak',
        ),
    )


# ---- 5. Snapshot Card (NO CGPA — 4 clean rings with orbiting dots) ----------
def profile_card(stats):
    h = 336
    repos_n = stats["repos"]["public_repos"]
    rings = (
        ring_svg(146, 94, 44, 0.88, "1.4K+", "Community", 0.2, 8.5)
        + ring_svg(348, 94, 44, 0.92, "1.3K+", "Tests", 0.3, 10.0)
        + ring_svg(550, 94, 44, 0.86, str(repos_n), "Repos", 0.4, 9.0)
        + ring_svg(752, 94, 44, 0.80, "4", "Certs", 0.5, 11.2)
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
            "Snapshot: 1,400+ community, 1,300+ tests, 26 repos, 4 certifications, and core stack.",
        ),
    )


# ---- 6. Projects Section Title + 6 Individual Clickable Spotlight Cards -----
def title_projects():
    h = 56
    body = (
        f'<text class="r" {d(0.1)} x="2" y="42" font-family="{SERIF}" font-size="38" fill="{TEXT}">'
        f'Featured <tspan font-style="italic" fill="{BLUE_SOFT}">projects</tspan></text>'
        f'<text class="f" {d(0.2)} x="{W - 2}" y="39" text-anchor="end" font-family="{MONO}" '
        f'font-size="12" fill="{MUTED}">TAP ANY CARD TO OPEN &#8599;</text>'
    )
    write("title-projects.svg", svg_wrap(W, h, body, ["serif", "serif-i", "mono"], "Featured projects"))


CARD_W = 292
CARD_H = 164
PROJECTS = [
    ("proj-aniob", "FLAGSHIP", "01", True, "ANIOb", "Open-source Android AI agent. 55+ commands, 1,300+ tests.", "Kotlin · LiteRT-LM"),
    ("proj-agentjobs", "LIVE", "02", False, "AgentJobs", "Autonomous job search, ATS fit & Playwright autofill.", "Python · Playwright"),
    ("proj-supplier", "LIVE", "03", False, "SupplierClarity AI", "Real-ESRGAN 2x-4x e-commerce image upscaler.", "TS · Real-ESRGAN"),
    ("proj-cloudfree", "MOBILE", "04", False, "CloudFree-Compute", "Mobile AI studio running on your own Kaggle GPU.", "React Native · Expo"),
    ("proj-8086", "PAPER", "05", False, "8086 Compiler", "Browser-only 8086 assembler & CPU simulator.", "Rust · WASM"),
]


def project_tile(idx, slug, tag, num, feat, title, desc, stack):
    col = idx % 3
    left = col * 6
    right = 12 - left
    sheen_delay = idx * 1.15
    fill = PANEL_ALT if feat else PANEL
    bcls = "bhl" if feat else "bh"
    stroke = BLUE if feat else BORDER
    pill_bg = BLUE if feat else "#16263F"
    pill_fg = DARK_INK if feat else ICE
    pw = max(68, int(len(tag) * 8.4 + 22))
    dlines = wrap(desc, 31)
    live_dot = (
        f'<circle class="live" cx="30" cy="29" r="3" fill="{pill_fg}"/>'
        if tag in ("FLAGSHIP", "LIVE")
        else ""
    )
    txt_x = 18 + pw / 2 + (4 if live_dot else 0)
    pw_adj = pw + (10 if live_dot else 0)

    body = f"""
<defs>
  <clipPath id="pc-{slug}"><rect width="{CARD_W}" height="{CARD_H}" rx="14"/></clipPath>
</defs>
<g class="r" {d(0.15 + idx * 0.08)}>
  <g clip-path="url(#pc-{slug})">
    <rect width="{CARD_W}" height="{CARD_H}" fill="{fill}"/>
    <rect class="sh" style="animation-delay:{sheen_delay:.2f}s" x="0" y="-20" width="76" height="{CARD_H + 40}" fill="#93C5FD" opacity="0.11"/>
  </g>
  <rect class="{bcls}" style="animation-delay:{sheen_delay:.2f}s" x="0.75" y="0.75" width="{CARD_W - 1.5}" height="{CARD_H - 1.5}" rx="13.25" fill="none" stroke="{stroke}" stroke-width="{"1.5" if feat else "1.2"}"/>
  <rect x="18" y="17" width="{pw_adj}" height="24" rx="12" fill="{pill_bg}"/>
  {live_dot}
  <text x="{txt_x:.1f}" y="33" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{pill_fg}">{escape(tag)}</text>
  <text x="{CARD_W - 18}" y="33" text-anchor="end" font-family="{MONO}" font-size="12" fill="{BLUE_SOFT}">{num}</text>
  <text x="18" y="70" font-family="{SANS}" font-weight="600" font-size="20" fill="{TEXT}">{escape(title)}</text>
  {text_lines(18, 98, dlines[:2], 19, f'font-family="{SANS}" font-size="13.5" fill="{TEXT_BODY}"')}
  <text x="18" y="144" font-family="{MONO}" font-size="11.5" fill="{BLUE_SOFT}">{escape(stack)}</text>
  <text class="nu" x="{CARD_W - 22}" y="144" text-anchor="end" font-family="{MONO}" font-size="13" fill="{ICE}">&#8599;</text>
</g>
"""
    write(
        f"{slug}.svg",
        svg_wrap(CARD_W, CARD_H, body, ["sans", "sans-b", "mono"], f"{title}: {desc}", left=left, right=right, bottom=12),
    )


def honors_tile():
    left, right = 12, 0
    body = f"""
<defs>
  <clipPath id="pc-honors"><rect width="{CARD_W}" height="{CARD_H}" rx="14"/></clipPath>
</defs>
<g class="r" {d(0.55)}>
  <g clip-path="url(#pc-honors)">
    <rect width="{CARD_W}" height="{CARD_H}" fill="#0C1524"/>
    <rect class="sh" style="animation-delay:5.75s" x="0" y="-20" width="76" height="{CARD_H + 40}" fill="#93C5FD" opacity="0.10"/>
  </g>
  <rect x="0.75" y="0.75" width="{CARD_W - 1.5}" height="{CARD_H - 1.5}" rx="13.25" fill="none" stroke="{BLUE}" stroke-opacity="0.75" stroke-width="1.3" stroke-dasharray="5 4"/>
  <text x="18" y="34" font-family="{MONO}" font-size="11.5" letter-spacing="0.8" fill="{BLUE_SOFT}">HONORS &amp; CERTS</text>
  <text x="18" y="68" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; Top 10 Unstop <tspan fill="{MUTED}">(17K)</tspan></text>
  <text x="18" y="92" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; Top 3 Samsung AI <tspan fill="{MUTED}">(33K)</tspan></text>
  <text x="18" y="116" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; MongoDB Assoc. Dev</text>
  <text x="18" y="140" font-family="{SANS}" font-size="13.5" fill="{TEXT}">&#9656; LangChain Deep Agents</text>
</g>
"""
    write(
        "proj-honors.svg",
        svg_wrap(CARD_W, CARD_H, body, ["sans", "mono"], "Honors and certifications", left=left, right=right, bottom=12),
    )


# ---- 7. Community & Leadership Banner (animated signal packets) -------------
def community_banner():
    h = 164
    static = bool(os.environ.get("STATIC"))
    pills = [
        ("1,400+ Members", 148),
        ("4,000+ Reached", 148),
        ("334 Colleges", 136),
        ("30+ Core Team", 142),
    ]
    px = 136
    pill_svg = []
    for i, (label, pw) in enumerate(pills):
        pill_svg.append(
            f'<rect class="bh" style="animation-delay:{i * 1.6:.2f}s" x="{px}" y="102" width="{pw}" height="34" rx="17" fill="{PANEL_ALT}" '
            f'stroke="{BLUE}" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="124" text-anchor="middle" font-family="{SANS}" '
            f'font-weight="600" font-size="13" fill="{ICE}">{escape(label)}</text>'
        )
        px += pw + 14

    packets = (
        ""
        if static
        else (
            f'<circle r="3" fill="{TEXT}"><animateMotion dur="2.2s" repeatCount="indefinite" path="M0,-12 L-13,10"/></circle>'
            f'<circle r="3" fill="{TEXT}"><animateMotion dur="2.2s" begin="0.7s" repeatCount="indefinite" path="M0,-12 L13,10"/></circle>'
            f'<circle r="2.6" fill="{BLUE_SOFT}"><animateMotion dur="2.2s" begin="1.4s" repeatCount="indefinite" path="M-13,10 L13,10"/></circle>'
        )
    )

    body = f"""
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
<g transform="translate(80 82)">
  <circle cx="0" cy="0" r="34" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>
  <line x1="0" y1="-12" x2="-13" y2="10" stroke="{BLUE}" stroke-width="1.8"/>
  <line x1="0" y1="-12" x2="13" y2="10" stroke="{BLUE}" stroke-width="1.8"/>
  <line x1="-13" y1="10" x2="13" y2="10" stroke="{BLUE}" stroke-width="1.5"/>
  <circle cx="0" cy="-12" r="5.5" fill="{BLUE_SOFT}"/>
  <circle cx="-13" cy="10" r="5" fill="{ICE}"/>
  <circle cx="13" cy="10" r="5" fill="{ICE}"/>
  {packets}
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
    static = bool(os.environ.get("STATIC"))
    motto_def = (
        ""
        if static
        else (
            f'<linearGradient id="autoPass" gradientUnits="userSpaceOnUse" x1="250" y1="0" x2="550" y2="0">'
            f'<stop offset="0" stop-color="{BLUE_SOFT}"/><stop offset=".42" stop-color="{BLUE_SOFT}"/>'
            f'<stop offset=".50" stop-color="#DBEAFE"/><stop offset=".58" stop-color="{BLUE_SOFT}"/>'
            f'<stop offset="1" stop-color="{BLUE_SOFT}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="-280 0;360 0;360 0" '
            f'keyTimes="0;.42;1" dur="6s" repeatCount="indefinite"/></linearGradient>'
        )
    )
    body = f"""
<defs>{motto_def}</defs>
<rect width="{W}" height="{h}" rx="18" fill="{BG}"/>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>

<text x="450" y="68" text-anchor="middle" font-family="{SERIF}" font-size="40" fill="{TEXT}">"Build. <tspan font-style="italic" fill="{BLUE_SOFT if static else "url(#autoPass)"}">Automate.</tspan> Lead. Repeat."</text>

<g transform="translate(450 112)">
  <rect x="-190" y="-16" width="380" height="32" rx="16" fill="{PANEL_ALT}" stroke="{BLUE}" stroke-opacity="0.65" stroke-width="1"/>
  <circle class="ping" cx="-168" cy="0" r="4.5" fill="{BLUE_SOFT}"/>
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
    title_projects()
    for i, proj in enumerate(PROJECTS):
        project_tile(i, *proj)
    honors_tile()
    community_banner()
    footer_quote()
