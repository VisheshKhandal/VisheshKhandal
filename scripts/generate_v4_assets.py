#!/usr/bin/env python3
"""Generate Developer Canvas V4 hero banner and featured project illustrations.

GitHub-native palette:
  Dark : bg #0D1117 | surface #161C26 | surface2 #1E2735 | text #E6EDF3 | muted #929EAE | border #30363D
         blue #8CB4E8 | coral #E5A181 | mint #91C9B6
  Light: bg #FFFFFF | surface #F6F8FA | surface2 #EAF0F6 | text #24292F | muted #57606A | border #D8DEE4
         blue #3068A6 | coral #A95C39 | green #377B64

Outputs (dark + light):
  - assets/banners/hero-{dark,light}.svg
  - assets/projects/upwrite-{dark,light}.svg
  - assets/projects/dsa-club-{dark,light}.svg
"""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#161C26",
        "surface2": "#1E2735",
        "text": "#E6EDF3",
        "text_sec": "#929EAE",
        "text_muted": "#6E7B8B",
        "border": "#30363D",
        "border_soft": "#242C37",
        "blue": "#8CB4E8",
        "blue_mid": "#5D82B4",
        "blue_deep": "#385275",
        "coral": "#E5A181",
        "coral_mid": "#B47557",
        "coral_deep": "#6E4431",
        "mint": "#91C9B6",
        "grid": "#263142",
        "shadow": "#070A0F",
        "glow_blue": "0.10",
        "glow_coral": "0.08",
        # Upwrite — restrained forest green & ivory
        "uw_bg": "#141D18",
        "uw_card": "#1C2821",
        "uw_card_front": "#223028",
        "uw_line": "#304337",
        "uw_green": "#89B096",
        "uw_ivory": "#EAE5DA",
        # DSA Club — restrained slate blue
        "dsa_bg": "#131A24",
        "dsa_card": "#1B2533",
        "dsa_line": "#2D3D52",
        "dsa_blue": "#8CB4E8",
        "dsa_blue_dim": "#50729E",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "surface2": "#EAF0F6",
        "text": "#24292F",
        "text_sec": "#57606A",
        "text_muted": "#6E7781",
        "border": "#D8DEE4",
        "border_soft": "#E5EAF0",
        "blue": "#3068A6",
        "blue_mid": "#4E82BD",
        "blue_deep": "#214975",
        "coral": "#A95C39",
        "coral_mid": "#C47D5B",
        "coral_deep": "#7A3F24",
        "green": "#377B64",
        "mint": "#377B64",
        "grid": "#DCE4EC",
        "shadow": "#A8B5C4",
        "glow_blue": "0.08",
        "glow_coral": "0.06",
        # Upwrite — restrained forest green & ivory
        "uw_bg": "#EDF2EE",
        "uw_card": "#F7F8F5",
        "uw_card_front": "#FFFEFA",
        "uw_line": "#C7D4CA",
        "uw_green": "#3A634C",
        "uw_ivory": "#28322C",
        # DSA Club — restrained slate blue
        "dsa_bg": "#EDF2F7",
        "dsa_card": "#FFFFFF",
        "dsa_line": "#C9D5E3",
        "dsa_blue": "#3068A6",
        "dsa_blue_dim": "#7097C2",
    },
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def write(rel: str, content: str) -> None:
    path = ASSETS / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Helper: Extruded 3D Polygon for the Hero Abstract </> Symbol
# ---------------------------------------------------------------------------
def extrude_poly(
    pts: list[tuple[float, float]],
    dx: float,
    dy: float,
    front_fill: str,
    side_fill: str,
    deep_fill: str,
    edge_stroke: str,
) -> str:
    """Render an extruded 3D prism from a 2D closed polygon."""
    def fmt(seq: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in seq)

    back = [(x + dx, y + dy) for x, y in pts]
    sides = []
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        x1, y1 = pts[i]
        x2, y2 = pts[j]
        # Shade faces pointing right/down darker for clean pseudo-lighting.
        cross_bias = (x2 - x1) * dy - (y2 - y1) * dx
        fill = side_fill if cross_bias > 0 else deep_fill
        quad = [pts[i], pts[j], back[j], back[i]]
        sides.append(f'<polygon points="{fmt(quad)}" fill="{fill}" stroke="{edge_stroke}" stroke-width="0.4" stroke-linejoin="round"/>')

    return (
        f'<g>'
        f'<polygon points="{fmt(back)}" fill="{deep_fill}" opacity="0.9"/>'
        f'{"".join(sides)}'
        f'<polygon points="{fmt(pts)}" fill="{front_fill}" stroke="{edge_stroke}" stroke-width="0.8" stroke-linejoin="round"/>'
        f'</g>'
    )


# ---------------------------------------------------------------------------
# 1. Animated Hero Banner (1200x360) — Split Composition + 3D </> Artwork
# ---------------------------------------------------------------------------
def build_hero(theme: str) -> str:
    t = THEMES[theme]

    # Rounded square artwork frame centered at (918, 180), 238x238, rx=28
    fx, fy, fw, fh, fr = 799.0, 61.0, 238.0, 238.0, 28.0
    # Approximate perimeter of rounded square: 4*(238-56) + 2*pi*28 ≈ 904 px
    perim = 904.0

    # Precision 2D polygons for <  /  > centered inside (918, 180)
    left_bracket = [
        (867, 134), (879, 146), (842, 180), (879, 214), (867, 226), (818, 180),
    ]
    slash_bar = [
        (927, 120), (944, 120), (906, 240), (889, 240),
    ]
    right_bracket = [
        (969, 134), (1018, 180), (969, 226), (957, 214), (994, 180), (957, 146),
    ]

    # Offset slightly up-left so +8,+10 extrusion centers neatly
    def shift(poly: list[tuple[float, float]], ox: float, oy: float) -> list[tuple[float, float]]:
        return [(x + ox, y + oy) for x, y in poly]

    lb_3d = extrude_poly(shift(left_bracket, -4, -5), 9, 10, t["blue"], t["blue_mid"], t["blue_deep"], t["blue"])
    sl_3d = extrude_poly(shift(slash_bar, -4, -5), 9, 10, t["coral"], t["coral_mid"], t["coral_deep"], t["coral"])
    rb_3d = extrude_poly(shift(right_bracket, -4, -5), 9, 10, t["blue"], t["blue_mid"], t["blue_deep"], t["blue"])

    # Faint architectural coordinate ticks along edges of the artwork frame
    ticks = []
    for offset in range(28, 220, 32):
        ticks.append(f'<line x1="{fx + offset}" y1="{fy}" x2="{fx + offset}" y2="{fy + 6}" stroke="{t["grid"]}" stroke-width="1"/>')
        ticks.append(f'<line x1="{fx}" y1="{fy + offset}" x2="{fx + 6}" y2="{fy + offset}" stroke="{t["grid"]}" stroke-width="1"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="360" viewBox="0 0 1200 360" role="img" aria-labelledby="hero-t hero-d">
  <title id="hero-t">Vishesh Khandal — Full-Stack Developer</title>
  <desc id="hero-d">Hero banner reading Hello, I'm Vishesh Khandal. Full-Stack Developer, Backend and Software Engineering, B.Tech ECE, JECRC, 2028, paired with an animated three-dimensional code bracket symbol.</desc>
  <defs>
    <radialGradient id="artGlow" cx="76%" cy="50%" r="34%">
      <stop offset="0%" stop-color="{t['blue']}" stop-opacity="{t['glow_blue']}"/>
      <stop offset="55%" stop-color="{t['coral']}" stop-opacity="{t['glow_coral']}"/>
      <stop offset="100%" stop-color="{t['surface']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sigLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['blue']}"/>
      <stop offset="68%" stop-color="{t['blue']}"/>
      <stop offset="68%" stop-color="{t['coral']}"/>
      <stop offset="100%" stop-color="{t['coral']}"/>
    </linearGradient>
    <linearGradient id="outlineTrail" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['blue']}"/>
      <stop offset="55%" stop-color="{t['coral']}"/>
      <stop offset="100%" stop-color="{t['blue']}"/>
    </linearGradient>
    <pattern id="mathGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="0.7" opacity="0.72"/>
    </pattern>
    <clipPath id="heroClip"><rect x="1" y="1" width="1198" height="358" rx="16"/></clipPath>
    <clipPath id="artClip"><rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{fr}"/></clipPath>
  </defs>
  <style>
    @keyframes floatBrk {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-6px); }}
    }}
    @keyframes floatSl {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-8px); }}
    }}
    @keyframes traceLoop {{
      0% {{ stroke-dashoffset: 0; }}
      100% {{ stroke-dashoffset: -{perim:.0f}; }}
    }}
    @keyframes shadowBreath {{
      0%, 100% {{ transform: scaleX(1); opacity: 0.24; }}
      50% {{ transform: scaleX(0.92); opacity: 0.16; }}
    }}
    .sym-l {{ animation: floatBrk 7.0s ease-in-out infinite; }}
    .sym-s {{ animation: floatSl 7.0s ease-in-out -1.2s infinite; }}
    .sym-r {{ animation: floatBrk 7.0s ease-in-out -2.4s infinite; }}
    .art-trace {{ animation: traceLoop 7.0s linear infinite; }}
    .art-shadow {{ animation: shadowBreath 7.0s ease-in-out infinite; transform-origin: 918px 264px; }}
    @media (prefers-reduced-motion: reduce) {{
      .sym-l, .sym-s, .sym-r, .art-trace, .art-shadow {{ animation: none !important; }}
    }}
  </style>

  <g clip-path="url(#heroClip)">
    <rect x="0" y="0" width="1200" height="360" fill="{t['surface']}"/>
    <rect x="0" y="0" width="1200" height="360" fill="url(#artGlow)"/>

    <!-- Left Split Composition -->
    <g>
      <text x="72" y="92" fill="{t['text_sec']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="500" letter-spacing="2.6">HELLO, I'M</text>

      <text x="72" y="158" fill="{t['text']}" font-family="{FONT_SANS}" font-size="56" font-weight="600" letter-spacing="-1.5">Vishesh Khandal<tspan fill="{t['coral']}">.</tspan></text>

      <!-- Short signature line combining soft blue and muted coral -->
      <rect x="72" y="176" width="66" height="3" rx="1.5" fill="{t['blue']}"/>
      <rect x="144" y="176" width="24" height="3" rx="1.5" fill="{t['coral']}"/>

      <text x="72" y="216" fill="{t['text']}" font-family="{FONT_SANS}" font-size="22.5" font-weight="500" letter-spacing="-0.2">Full-Stack Developer</text>
      <text x="72" y="246" fill="{t['text_sec']}" font-family="{FONT_SANS}" font-size="16" font-weight="400">Backend &amp; Software Engineering</text>

      <text x="72" y="294" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="12" letter-spacing="0.4">B.Tech ECE · JECRC · 2028</text>
    </g>

    <!-- Right Custom 3D Abstract </> Artwork -->
    <g>
      <!-- Panel base + faint mathematical grid -->
      <g clip-path="url(#artClip)">
        <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{t['surface2']}" opacity="0.62"/>
        <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="url(#mathGrid)"/>
        <!-- Faint center drafting crosshairs -->
        <line x1="918" y1="{fy}" x2="918" y2="{fy + fh}" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="4 4"/>
        <line x1="{fx}" y1="180" x2="{fx + fw}" y2="180" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="4 4"/>
        {''.join(ticks)}
        <!-- Grounded ambient shadow -->
        <ellipse class="art-shadow" cx="918" cy="264" rx="78" ry="11" fill="{t['shadow']}"/>
      </g>

      <!-- Static subtle hairline outline -->
      <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{fr}" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
      <!-- Thin travelling accent outline -->
      <rect class="art-trace" x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="{fr}" fill="none"
            stroke="url(#outlineTrail)" stroke-width="2" stroke-linecap="round"
            stroke-dasharray="138 {perim - 138:.0f}"/>

      <!-- 3D Extruded Code Brackets & Central Coral Slash -->
      <g class="sym-l">{lb_3d}</g>
      <g class="sym-s">{sl_3d}</g>
      <g class="sym-r">{rb_3d}</g>
    </g>
  </g>

  <rect x="1" y="1" width="1198" height="358" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.2"/>
</svg>
"""


# ---------------------------------------------------------------------------
# 2. Featured Project 01 — Upwrite (Forest green & ivory, 6s motion)
# ---------------------------------------------------------------------------
def build_upwrite(theme: str) -> str:
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="560" height="330" viewBox="0 0 560 330" role="img" aria-labelledby="uw-t uw-d">
  <title id="uw-t">Upwrite — Conceptual Product Illustration</title>
  <desc id="uw-d">Overlapping reading and writing interface sheets in restrained forest green and ivory with subtle document-layer movement and a connected note workflow.</desc>
  <defs>
    <radialGradient id="uwGlow" cx="56%" cy="46%" r="54%">
      <stop offset="0%" stop-color="{t['uw_green']}" stop-opacity="{'0.14' if theme == 'dark' else '0.12'}"/>
      <stop offset="100%" stop-color="{t['uw_bg']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="uwClip"><rect x="1" y="1" width="558" height="328" rx="16"/></clipPath>
  </defs>
  <style>
    @keyframes uwRear {{ 0%,100% {{ transform: translateY(0px) rotate(-2.5deg); }} 50% {{ transform: translateY(-7px) rotate(-1.5deg); }} }}
    @keyframes uwMain {{ 0%,100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
    @keyframes uwSide {{ 0%,100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(6px); }} }}
    @keyframes uwHighlight {{ 0%,100% {{ width: 32px; }} 50% {{ width: 142px; }} }}
    .uw-rear {{ animation: uwRear 6.4s ease-in-out infinite; transform-origin: 180px 175px; }}
    .uw-main {{ animation: uwMain 6.4s ease-in-out -1.6s infinite; }}
    .uw-side {{ animation: uwSide 6.4s ease-in-out -0.8s infinite; }}
    .uw-hl {{ animation: uwHighlight 6.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .uw-rear, .uw-main, .uw-side, .uw-hl {{ animation: none !important; }}
    }}
  </style>

  <g clip-path="url(#uwClip)">
    <rect x="0" y="0" width="560" height="330" fill="{t['uw_bg']}"/>
    <rect x="0" y="0" width="560" height="330" fill="url(#uwGlow)"/>

    <!-- Back reading sheet -->
    <g class="uw-rear">
      <rect x="52" y="70" width="212" height="196" rx="11" fill="{t['uw_card']}" stroke="{t['uw_line']}" stroke-width="1.2" opacity="0.9"/>
      <rect x="76" y="98" width="92" height="6" rx="3" fill="{t['uw_line']}"/>
      <rect x="76" y="116" width="154" height="4.5" rx="2" fill="{t['uw_line']}" opacity="0.72"/>
      <rect x="76" y="130" width="142" height="4.5" rx="2" fill="{t['uw_line']}" opacity="0.6"/>
      <rect x="76" y="144" width="150" height="4.5" rx="2" fill="{t['uw_line']}" opacity="0.5"/>
    </g>

    <!-- Primary writing & reading interface -->
    <g class="uw-main">
      <rect x="116" y="54" width="276" height="224" rx="12" fill="{t['uw_card_front']}" stroke="{t['uw_green']}" stroke-width="1.3"/>
      <!-- Minimal top bar -->
      <circle cx="138" cy="76" r="3" fill="{t['uw_line']}"/>
      <circle cx="150" cy="76" r="3" fill="{t['uw_line']}"/>
      <line x1="116" y1="92" x2="392" y2="92" stroke="{t['uw_line']}" stroke-width="1"/>
      <!-- Title & prose blocks -->
      <rect x="142" y="112" width="116" height="8" rx="4" fill="{t['uw_ivory']}" opacity="0.88"/>
      <rect x="142" y="138" width="220" height="5" rx="2.5" fill="{t['uw_ivory']}" opacity="0.24"/>
      <rect x="142" y="152" width="204" height="5" rx="2.5" fill="{t['uw_ivory']}" opacity="0.20"/>
      <!-- Highlighted passage sweeping softly -->
      <rect x="142" y="168" width="166" height="15" rx="3.5" fill="{t['uw_green']}" opacity="0.14"/>
      <rect class="uw-hl" x="142" y="168" width="90" height="15" rx="3.5" fill="{t['uw_green']}" opacity="0.28"/>
      <rect x="142" y="173" width="194" height="5" rx="2.5" fill="{t['uw_ivory']}" opacity="0.52"/>
      <rect x="142" y="198" width="212" height="5" rx="2.5" fill="{t['uw_ivory']}" opacity="0.22"/>
      <rect x="142" y="212" width="174" height="5" rx="2.5" fill="{t['uw_ivory']}" opacity="0.18"/>
      <line x1="142" y1="240" x2="366" y2="240" stroke="{t['uw_line']}" stroke-width="1"/>
      <rect x="142" y="253" width="64" height="5" rx="2.5" fill="{t['uw_green']}" opacity="0.65"/>
      <rect x="316" y="253" width="50" height="5" rx="2.5" fill="{t['uw_line']}"/>
    </g>

    <!-- Connected knowledge note card -->
    <g class="uw-side">
      <path d="M 392,174 C 414,174 416,136 436,136" fill="none" stroke="{t['uw_green']}" stroke-width="1.3" stroke-dasharray="3 3" opacity="0.8"/>
      <circle cx="392" cy="174" r="3" fill="{t['uw_green']}"/>
      <circle r="2.8" fill="{t['uw_green']}">
        <animateMotion dur="3.6s" repeatCount="indefinite" path="M 392,174 C 414,174 416,136 436,136"/>
        <animate attributeName="opacity" values="0;1;0" dur="3.6s" repeatCount="indefinite"/>
      </circle>
      <rect x="424" y="96" width="108" height="104" rx="10" fill="{t['uw_card_front']}" stroke="{t['uw_line']}" stroke-width="1.2"/>
      <circle cx="442" cy="118" r="4" fill="{t['coral']}"/>
      <rect x="454" y="114" width="54" height="6" rx="3" fill="{t['uw_ivory']}" opacity="0.72"/>
      <rect x="438" y="138" width="78" height="4.5" rx="2" fill="{t['uw_ivory']}" opacity="0.28"/>
      <rect x="438" y="152" width="68" height="4.5" rx="2" fill="{t['uw_ivory']}" opacity="0.22"/>
      <rect x="438" y="166" width="72" height="4.5" rx="2" fill="{t['uw_ivory']}" opacity="0.20"/>
      <rect x="438" y="182" width="42" height="4" rx="2" fill="{t['uw_green']}" opacity="0.58"/>
    </g>

    <text x="536" y="308" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="9" letter-spacing="0.8">CONCEPTUAL PREVIEW</text>
  </g>
  <rect x="1" y="1" width="558" height="328" rx="16" fill="none" stroke="{t['uw_line']}" stroke-width="1.2"/>
</svg>
"""


# ---------------------------------------------------------------------------
# 3. Featured Project 02 — DSA Club (Slate blue, 6.5s connected nodes)
# ---------------------------------------------------------------------------
def build_dsa_club(theme: str) -> str:
    t = THEMES[theme]
    path_main = "M 92,202 C 134,202 142,138 186,138 C 232,138 242,204 288,204 C 334,204 342,120 388,120 C 424,120 436,162 468,162"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="560" height="330" viewBox="0 0 560 330" role="img" aria-labelledby="dc-t dc-d">
  <title id="dc-t">DSA Club — Conceptual Product Illustration</title>
  <desc id="dc-d">Slate-blue learning interface showing connected algorithmic learning-path nodes with smooth animated traversal and progress indicators.</desc>
  <defs>
    <radialGradient id="dcGlow" cx="50%" cy="48%" r="54%">
      <stop offset="0%" stop-color="{t['dsa_blue']}" stop-opacity="{'0.14' if theme == 'dark' else '0.11'}"/>
      <stop offset="100%" stop-color="{t['dsa_bg']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="dcClip"><rect x="1" y="1" width="558" height="328" rx="16"/></clipPath>
  </defs>
  <style>
    @keyframes dcFlow {{ 0% {{ stroke-dashoffset: 480; }} 100% {{ stroke-dashoffset: 0; }} }}
    @keyframes dcArc {{ 0%,100% {{ stroke-dashoffset: 54; }} 50% {{ stroke-dashoffset: 22; }} }}
    @keyframes dcPulse {{ 0%,100% {{ opacity: 0.6; }} 50% {{ opacity: 1; }} }}
    .dc-path {{ animation: dcFlow 6.5s linear infinite; }}
    .dc-ring {{ animation: dcArc 6.5s ease-in-out infinite; }}
    .dc-dot  {{ animation: dcPulse 3.25s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .dc-path, .dc-ring, .dc-dot {{ animation: none !important; }}
    }}
  </style>

  <g clip-path="url(#dcClip)">
    <rect x="0" y="0" width="560" height="330" fill="{t['dsa_bg']}"/>
    <rect x="0" y="0" width="560" height="330" fill="url(#dcGlow)"/>

    <!-- Main structured learning path card -->
    <rect x="38" y="54" width="484" height="222" rx="12" fill="{t['dsa_card']}" stroke="{t['dsa_line']}" stroke-width="1.2"/>
    <text x="64" y="82" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.2">LEARNING PATH</text>
    <rect x="388" y="72" width="108" height="6" rx="3" fill="{t['dsa_line']}"/>
    <rect x="388" y="72" width="72" height="6" rx="3" fill="{t['dsa_blue']}" opacity="0.8"/>

    <!-- Base branch connections -->
    <path d="M 186,138 C 218,138 228,116 266,116" fill="none" stroke="{t['dsa_line']}" stroke-width="1.6" stroke-dasharray="3 3"/>
    <path d="M 288,204 C 318,204 330,232 368,232" fill="none" stroke="{t['dsa_line']}" stroke-width="1.6" stroke-dasharray="3 3"/>
    <path d="{path_main}" fill="none" stroke="{t['dsa_line']}" stroke-width="2.6" stroke-linecap="round"/>

    <!-- Smoothly animated learning-path traversal -->
    <path class="dc-path" d="{path_main}" fill="none" stroke="{t['dsa_blue']}" stroke-width="2.8" stroke-linecap="round"
          stroke-dasharray="92 388"/>

    <!-- Secondary branch nodes -->
    <circle cx="266" cy="116" r="6" fill="{t['dsa_card']}" stroke="{t['dsa_blue_dim']}" stroke-width="1.6"/>
    <circle cx="368" cy="232" r="6" fill="{t['dsa_card']}" stroke="{t['dsa_blue_dim']}" stroke-width="1.6"/>

    <!-- Primary path nodes -->
    <g>
      <circle cx="92" cy="202" r="11" fill="{t['dsa_card']}" stroke="{t['dsa_blue']}" stroke-width="2"/>
      <circle cx="92" cy="202" r="4" fill="{t['dsa_blue']}"/>
      <rect x="68" y="224" width="48" height="5" rx="2.5" fill="{t['dsa_line']}"/>
    </g>
    <g>
      <circle cx="186" cy="138" r="11" fill="{t['dsa_card']}" stroke="{t['dsa_blue']}" stroke-width="2"/>
      <circle class="dc-dot" cx="186" cy="138" r="4" fill="{t['mint']}"/>
      <rect x="162" y="160" width="48" height="5" rx="2.5" fill="{t['dsa_line']}"/>
    </g>
    <g>
      <circle cx="288" cy="204" r="11" fill="{t['dsa_card']}" stroke="{t['dsa_blue']}" stroke-width="2"/>
      <circle cx="288" cy="204" r="4" fill="{t['dsa_blue']}"/>
      <rect x="264" y="226" width="48" height="5" rx="2.5" fill="{t['dsa_line']}"/>
    </g>
    <g>
      <circle cx="388" cy="120" r="11" fill="{t['dsa_card']}" stroke="{t['dsa_blue']}" stroke-width="2"/>
      <circle class="dc-dot" cx="388" cy="120" r="4" fill="{t['coral']}"/>
      <rect x="364" y="142" width="48" height="5" rx="2.5" fill="{t['dsa_line']}"/>
    </g>
    <!-- Progress ring end node -->
    <g>
      <circle cx="468" cy="162" r="22" fill="none" stroke="{t['dsa_line']}" stroke-width="4"/>
      <circle class="dc-ring" cx="468" cy="162" r="22" fill="none" stroke="{t['dsa_blue']}" stroke-width="4"
              stroke-linecap="round" stroke-dasharray="138" stroke-dashoffset="42"
              transform="rotate(-90 468 162)"/>
      <circle cx="468" cy="162" r="5" fill="{t['mint']}"/>
    </g>

    <!-- Spaced repetition interval ticks along bottom -->
    <g transform="translate(64, 248)">
      <rect x="0" y="6" width="22" height="5" rx="2.5" fill="{t['dsa_blue']}" opacity="0.45"/>
      <rect x="30" y="4" width="32" height="7" rx="3.5" fill="{t['dsa_blue']}" opacity="0.62"/>
      <rect x="70" y="2" width="46" height="9" rx="4" fill="{t['dsa_blue']}" opacity="0.80"/>
      <rect x="124" y="0" width="64" height="11" rx="4" fill="{t['mint']}" opacity="0.72"/>
    </g>

    <text x="536" y="308" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="9" letter-spacing="0.8">CONCEPTUAL PREVIEW</text>
  </g>
  <rect x="1" y="1" width="558" height="328" rx="16" fill="none" stroke="{t['dsa_line']}" stroke-width="1.2"/>
</svg>
"""


def main() -> int:
    for theme in ("dark", "light"):
        write(f"banners/hero-{theme}.svg", build_hero(theme))
        write(f"projects/upwrite-{theme}.svg", build_upwrite(theme))
        write(f"projects/dsa-club-{theme}.svg", build_dsa_club(theme))
    print("[ok] Generated Developer Canvas V4 hero and featured project SVGs (dark + light).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
