#!/usr/bin/env python3
"""Download authentic official technology logos locally into assets/icons/.

Sources (vendored locally so GitHub README rendering has zero external image
runtime dependencies):
  - Devicon v2.17.0 (MIT License): https://github.com/devicons/devicon
  - Simple Icons v14.11.0 (CC0-1.0 Universal): https://github.com/simple-icons/simple-icons
"""

from __future__ import annotations

import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"

DEVICON = "https://cdn.jsdelivr.net/gh/devicons/devicon@v2.17.0/icons"
SIMPLE = "https://cdn.jsdelivr.net/npm/simple-icons@14.11.0/icons"

DEVICON_COLOR = {
    "cpp": f"{DEVICON}/cplusplus/cplusplus-original.svg",
    "javascript": f"{DEVICON}/javascript/javascript-original.svg",
    "typescript": f"{DEVICON}/typescript/typescript-original.svg",
    "react": f"{DEVICON}/react/react-original.svg",
    "redux": f"{DEVICON}/redux/redux-original.svg",
    "tailwind": f"{DEVICON}/tailwindcss/tailwindcss-original.svg",
    "nodejs": f"{DEVICON}/nodejs/nodejs-original.svg",
    "mongodb": f"{DEVICON}/mongodb/mongodb-original.svg",
    "postgresql": f"{DEVICON}/postgresql/postgresql-original.svg",
    "mysql": f"{DEVICON}/mysql/mysql-original.svg",
    "git": f"{DEVICON}/git/git-original.svg",
    "vscode": f"{DEVICON}/vscode/vscode-original.svg",
}

SIMPLE_THEMED = {
    "nextjs": f"{SIMPLE}/nextdotjs.svg",
    "express": f"{SIMPLE}/express.svg",
    "github": f"{SIMPLE}/github.svg",
    "vercel": f"{SIMPLE}/vercel.svg",
    "render": f"{SIMPLE}/render.svg",
}

DARK_INK = "#E6EDF3"
LIGHT_INK = "#24292F"

CONCEPT_ICONS = {
    "rest-api": """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{ink}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="REST APIs">
  <path d="M4 8h13"/>
  <path d="M13 4l4 4-4 4"/>
  <path d="M20 16H7"/>
  <path d="M11 12l-4 4 4 4"/>
</svg>
""",
    "websockets": """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{ink}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="WebSockets">
  <circle cx="12" cy="12" r="2.2" fill="{accent}" stroke="{accent}"/>
  <path d="M7.8 7.8a6 6 0 0 0 0 8.4"/>
  <path d="M16.2 7.8a6 6 0 0 1 0 8.4"/>
  <path d="M4.8 4.8a10.2 10.2 0 0 0 0 14.4" opacity="0.65"/>
  <path d="M19.2 4.8a10.2 10.2 0 0 1 0 14.4" opacity="0.65"/>
</svg>
""",
}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "canvas-v4-icons/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def normalize_svg(svg: str) -> str:
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.DOTALL)
    if "<script" in svg.lower() or "<foreignobject" in svg.lower():
        raise ValueError("Refusing SVG containing script/foreignObject")
    return svg.strip() + "\n"


def colorize_simple_icon(svg: str, fill_hex: str) -> str:
    svg = normalize_svg(svg)
    if 'fill="' in svg.split(">", 1)[0]:
        svg = re.sub(r'fill="[^"]*"', f'fill="{fill_hex}"', svg, count=1)
    else:
        svg = svg.replace("<svg ", f'<svg fill="{fill_hex}" ', 1)
    return svg


def main() -> int:
    ICONS.mkdir(parents=True, exist_ok=True)
    for name, url in DEVICON_COLOR.items():
        data = normalize_svg(fetch(url))
        tag_end = data.find(">")
        head = re.sub(r'\s(?:width|height)="[^"]*"', "", data[:tag_end])
        (ICONS / f"{name}.svg").write_text(head + ' width="24" height="24"' + data[tag_end:], encoding="utf-8")
        print(f"  [devicon] {name}.svg")

    for name, url in SIMPLE_THEMED.items():
        raw = fetch(url)
        (ICONS / f"{name}-dark.svg").write_text(colorize_simple_icon(raw, DARK_INK), encoding="utf-8")
        (ICONS / f"{name}-light.svg").write_text(colorize_simple_icon(raw, LIGHT_INK), encoding="utf-8")
        print(f"  [simple-icons] {name}-dark.svg / {name}-light.svg")

    for name, tmpl in CONCEPT_ICONS.items():
        (ICONS / f"{name}-dark.svg").write_text(tmpl.format(ink="#8CB4E8", accent="#91C9B6"), encoding="utf-8")
        (ICONS / f"{name}-light.svg").write_text(tmpl.format(ink="#3068A6", accent="#377B64"), encoding="utf-8")
        print(f"  [line-icon] {name}-dark.svg / {name}-light.svg")

    (ICONS / "ATTRIBUTION.md").write_text(
        """# Technology Icons Attribution

- **Devicon v2.17.0** (MIT License) — https://github.com/devicons/devicon  
  C++, JavaScript, TypeScript, React, Redux Toolkit, Tailwind CSS, Node.js, MongoDB, PostgreSQL, MySQL, Git, VS Code.
- **Simple Icons v14.11.0** (CC0-1.0 Universal) — https://github.com/simple-icons/simple-icons  
  Next.js, Express.js, GitHub, Vercel, Render (theme ink variants only; geometry unmodified).
- **Custom Line Icons** — REST APIs, WebSockets (vendor-neutral glyphs matched to Developer Canvas V4 palette).

Regenerate with: `python scripts/download_icons.py`
""",
        encoding="utf-8",
    )
    print("[ok] Icons updated for Developer Canvas V4.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
