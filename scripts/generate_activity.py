#!/usr/bin/env python3
"""Generate Developer Canvas V4 GitHub activity summary and contribution snake SVGs.

Uses only the Python standard library — zero external pip dependencies.

Data sources (100% genuine, never fabricated):
  - GitHub REST API (/users/<user>, /users/<user>/repos, /repos/<user>/<repo>/languages)
  - GitHub GraphQL API (contributionCalendar) when GITHUB_TOKEN is available, or
    public GitHub contributions fragment (/users/<user>/contributions) as fallback.

Outputs (written to --out-dir, default assets/animations):
  - activity-dark.svg / activity-light.svg (compact stats + repository languages)
  - snake-dark.svg / snake-light.svg (with --include-snake; soft coral snake + muted green cells)
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "visheshkhandal-canvas-v4/1.0"
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#161C26",
        "surface2": "#1E2735",
        "border": "#30363D",
        "border_soft": "#242C37",
        "text": "#E6EDF3",
        "text_sec": "#929EAE",
        "text_muted": "#6E7B8B",
        "blue": "#8CB4E8",
        "coral": "#E5A181",
        "mint": "#91C9B6",
        # Muted green contribution cells + soft coral snake
        "levels": ["#1B222C", "#244238", "#326352", "#4B8F78", "#91C9B6"],
        "snake_head": "#E5A181",
        "snake_body": "#D39070",
        "snake_tail": "#B87A5C",
        "snake_eye": "#161C26",
        "lang_palette": {
            "TypeScript": "#8CB4E8",
            "JavaScript": "#91C9B6",
            "CSS": "#A89FD8",
            "HTML": "#E5A181",
            "Jupyter Notebook": "#7FA0BD",
            "Python": "#6EA98F",
            "TeX": "#8B949E",
        },
        "fallback": ["#8CB4E8", "#91C9B6", "#E5A181", "#7FA0BD", "#8B949E"],
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "surface2": "#EAF0F6",
        "border": "#D8DEE4",
        "border_soft": "#E5EAF0",
        "text": "#24292F",
        "text_sec": "#57606A",
        "text_muted": "#6E7781",
        "blue": "#3068A6",
        "coral": "#A95C39",
        "mint": "#377B64",
        # Muted green contribution cells + coral snake
        "levels": ["#EBEEF2", "#CBE3D9", "#8BC2AE", "#529B81", "#377B64"],
        "snake_head": "#A95C39",
        "snake_body": "#BC7250",
        "snake_tail": "#CE8C6C",
        "snake_eye": "#FFFFFF",
        "lang_palette": {
            "TypeScript": "#3068A6",
            "JavaScript": "#377B64",
            "CSS": "#6A5FA3",
            "HTML": "#A95C39",
            "Jupyter Notebook": "#4F7094",
            "Python": "#2D6A54",
            "TeX": "#6E7781",
        },
        "fallback": ["#3068A6", "#377B64", "#A95C39", "#4F7094", "#6E7781"],
    },
}


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def http_get_json(url: str, token: str | None = None) -> Any:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_get_text(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; CanvasV4/1.0)", "Accept": "text/html"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_contributions_graphql(username: str, token: str) -> tuple[int, list[dict[str, Any]]]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        method="POST",
        headers={
            "User-Agent": USER_AGENT,
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("errors"):
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days: list[dict[str, Any]] = []
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            days.append(
                {
                    "date": day["date"],
                    "count": int(day["contributionCount"]),
                    "level": level_map.get(day["contributionLevel"], 0),
                }
            )
    days.sort(key=lambda d: d["date"])
    return int(cal["totalContributions"]), days


def fetch_contributions_public(username: str) -> tuple[int, list[dict[str, Any]]]:
    raw_html = http_get_text(f"https://github.com/users/{username}/contributions")
    total_match = re.search(r"([0-9,]+)\s+contributions?\s+in the last year", raw_html)
    reported = int(total_match.group(1).replace(",", "")) if total_match else 0

    tooltips: dict[str, int] = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', raw_html, flags=re.DOTALL):
        body = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        cnt = re.match(r"(\d+)\s+contributions?\s+on\s+", body)
        if cnt:
            tooltips[m.group(1)] = int(cnt.group(1))
        elif body.lower().startswith("no contributions"):
            tooltips[m.group(1)] = 0

    days: list[dict[str, Any]] = []
    for tag_m in re.finditer(r"<td\b[^>]*ContributionCalendar-day[^>]*>", raw_html):
        tag = tag_m.group(0)
        date_m = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        level_m = re.search(r'data-level="(\d+)"', tag)
        id_m = re.search(r'id="([^"]+)"', tag)
        if not date_m or not level_m:
            continue
        days.append(
            {
                "date": date_m.group(1),
                "count": tooltips.get(id_m.group(1), 0) if id_m else 0,
                "level": int(level_m.group(1)),
            }
        )
    if not days:
        raise RuntimeError("Could not parse contribution calendar days.")
    days.sort(key=lambda d: d["date"])
    return (reported if reported > 0 else sum(d["count"] for d in days)), days


def fetch_github_data(username: str, token: str | None) -> dict[str, Any]:
    user = http_get_json(f"https://api.github.com/users/{username}", token)
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = http_get_json(f"https://api.github.com/users/{username}/repos?per_page=100&page={page}&type=owner", token)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    non_fork = [r for r in repos if not r.get("fork") and not r.get("private")]
    stars = sum(int(r.get("stargazers_count", 0)) for r in non_fork)

    lang_bytes: dict[str, int] = {}
    for repo in non_fork:
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            rl = http_get_json(lang_url, token)
            for lang, bcount in rl.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(bcount)
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                raise RuntimeError(f"GitHub API rate limit hit (HTTP {exc.code}). Provide GITHUB_TOKEN or retry later.") from exc

    total_contribs = 0
    days: list[dict[str, Any]] = []
    if token:
        try:
            total_contribs, days = fetch_contributions_graphql(username, token)
        except Exception as exc:
            print(f"[warn] GraphQL failed ({exc}); using public contribution calendar.", file=sys.stderr)
    if not days:
        total_contribs, days = fetch_contributions_public(username)

    active_days = sum(1 for d in days if d["count"] > 0)
    return {
        "username": user.get("login", username),
        "name": user.get("name") or username,
        "public_repos": int(user.get("public_repos", len(non_fork))),
        "non_fork_repos": len(non_fork),
        "stars": stars,
        "total_contributions": total_contribs,
        "active_days": active_days,
        "days": days,
        "languages": sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True),
        "snapshot_date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def group_into_weeks(days: list[dict[str, Any]]) -> list[list[dict[str, Any] | None]]:
    if not days:
        return []
    first_date = dt.date.fromisoformat(days[0]["date"])
    lead_pad = (first_date.weekday() + 1) % 7
    grid: list[dict[str, Any] | None] = [None] * lead_pad + list(days)
    while len(grid) % 7 != 0:
        grid.append(None)
    return [grid[i : i + 7] for i in range(0, len(grid), 7)]


# ---------------------------------------------------------------------------
# 1. Compact GitHub Activity & Repository Languages Strip (1200x164)
# ---------------------------------------------------------------------------
def render_activity_svg(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    langs: list[tuple[str, int]] = data["languages"]
    total = sum(b for _, b in langs) or 1

    # Display top 4 + Other so the card stays airy and uncluttered.
    top: list[tuple[str, int]] = list(langs[:4])
    rest = sum(b for _, b in langs[4:])
    if rest > 0:
        top.append(("Other", rest))

    def lcol(name: str, i: int) -> str:
        if name == "Other":
            return t["text_muted"]
        return t["lang_palette"].get(name, t["fallback"][i % len(t["fallback"])])

    bx, by, bw, bh = 568.0, 74.0, 596.0, 10.0
    segs = []
    cx = bx
    for i, (name, bcount) in enumerate(top):
        frac = bcount / total
        sw = max(frac * bw, 3.0) if i < len(top) - 1 else (bx + bw - cx)
        if cx + sw > bx + bw:
            sw = bx + bw - cx
        if sw <= 0:
            continue
        segs.append(f'<rect x="{cx:.1f}" y="{by}" width="{sw:.1f}" height="{bh}" fill="{lcol(name, i)}"/>')
        cx += sw

    legend = []
    lx = 568.0
    for i, (name, bcount) in enumerate(top):
        pct = (bcount / total) * 100.0
        pct_str = f"{pct:.1f}%" if pct >= 0.1 else "<0.1%"
        col = lcol(name, i)
        legend.append(
            f'<circle cx="{lx + 4:.1f}" cy="108" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 13:.1f}" y="112" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="11.5" font-weight="500">{esc(name)} '
            f'<tspan fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="10.2">{esc(pct_str)}</tspan></text>'
        )
        lx += 48 + len(name) * 6.8 + len(pct_str) * 6.2

    metrics = [
        ("Contributions (1y)", str(data["total_contributions"]), t["mint"]),
        ("Active days", str(data["active_days"]), t["blue"]),
        ("Public repos", str(data["public_repos"]), t["coral"]),
        ("Stars", str(data["stars"]), t["text_sec"]),
    ]
    metric_els = []
    for i, (label, val, col) in enumerate(metrics):
        mx = 34 + i * 124
        metric_els.append(
            f'<text x="{mx}" y="70" fill="{t["text_muted"]}" font-family="{FONT_SANS}" font-size="11">{esc(label)}</text>'
            f'<text x="{mx}" y="102" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="25" font-weight="600" letter-spacing="-0.6">{esc(val)}</text>'
            f'<line x1="{mx}" y1="114" x2="{mx + 22}" y2="114" stroke="{col}" stroke-width="2"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="156" viewBox="0 0 1200 156" role="img" aria-labelledby="ac-t ac-d">
  <title id="ac-t">GitHub Activity and Repository Language Distribution</title>
  <desc id="ac-d">{data['total_contributions']} contributions in the past year across {data['active_days']} active days, {data['public_repos']} public repositories, {data['stars']} stars.</desc>
  <defs>
    <clipPath id="barClip"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5"/></clipPath>
  </defs>
  <rect x="1" y="1" width="1198" height="154" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1"/>

  <text x="34" y="34" fill="{t['text_sec']}" font-family="{FONT_MONO}" font-size="10" font-weight="500" letter-spacing="1.4">GITHUB SNAPSHOT · @{esc(data['username'])}</text>
  <text x="1164" y="34" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="9.5">UPDATED {esc(data['snapshot_date'])}</text>
  <line x1="34" y1="46" x2="1164" y2="46" stroke="{t['border_soft']}" stroke-width="1"/>

  {''.join(metric_els)}

  <line x1="538" y1="62" x2="538" y2="122" stroke="{t['border_soft']}" stroke-width="1"/>

  <text x="568" y="66" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="11">Repository languages (public non-fork repos, by bytes)</text>
  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="{t['surface2']}"/>
  <g clip-path="url(#barClip)">{''.join(segs)}</g>
  {''.join(legend)}

  <text x="34" y="140" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="8.6">Source: GitHub public API &amp; contribution calendar — repository bytes do not measure proficiency in every language.</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 2. Custom Contribution Snake (1200x218) — Soft Coral Snake & Muted Green Cells
# ---------------------------------------------------------------------------
def render_snake_svg(data: dict[str, Any], theme_name: str) -> str:
    t = THEMES[theme_name]
    weeks = group_into_weeks(data["days"])
    n_weeks = len(weeks)
    cell, gap = 16.0, 4.0
    pitch = cell + gap
    pad_y = 48.0
    width = 1200
    grid_w = n_weeks * pitch - gap
    offset_x = (width - grid_w) / 2.0

    cells_svg: list[str] = []
    path_coords: list[tuple[float, float]] = []
    eaten_order: list[tuple[int, int, int, float]] = []
    seq = []
    for r in range(7):
        cols = range(n_weeks) if r % 2 == 0 else range(n_weeks - 1, -1, -1)
        for w in cols:
            seq.append((w, r, weeks[w][r]))

    total_steps = max(len(seq), 1)
    for idx, (w, r, day) in enumerate(seq):
        path_coords.append((offset_x + w * pitch + cell / 2.0, pad_y + r * pitch + cell / 2.0))
        if day and day["count"] > 0:
            eaten_order.append((w, r, int(day["level"]), idx / total_steps))

    anim_dur = 28.0
    for w_idx, col in enumerate(weeks):
        for r_idx, day in enumerate(col):
            if day is None:
                continue
            x = offset_x + w_idx * pitch
            y = pad_y + r_idx * pitch
            lvl = max(0, min(4, int(day["level"])))
            fill = t["levels"][lvl]
            cnt = int(day["count"])
            cls_attr = f' class="c-{w_idx}-{r_idx}"' if cnt > 0 else ""
            cells_svg.append(
                f'<rect{cls_attr} x="{x:.1f}" y="{y:.1f}" width="{cell:.0f}" height="{cell:.0f}" rx="4" '
                f'fill="{fill}"><title>{esc(day["date"])}: {cnt} contribution{"s" if cnt != 1 else ""}</title></rect>'
            )

    eat_styles = []
    for w, r, lvl, frac in eaten_order:
        p = max(1.0, min(94.0, frac * 100.0))
        p_after = min(96.0, p + 1.8)
        base = t["levels"][lvl]
        eaten = t["levels"][0]
        eat_styles.append(
            f"@keyframes e{w}_{r} {{ 0%,{p:.2f}% {{ fill:{base}; }} {p_after:.2f}%,96% {{ fill:{eaten}; }} 100% {{ fill:{base}; }} }}"
            f" .c-{w}-{r} {{ animation: e{w}_{r} {anim_dur:.0f}s linear infinite; }}"
        )

    motion_path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(path_coords))
    seg_specs = [
        (-5.20, 14.5, t["snake_head"], 1.00, True),
        (-5.38, 13.0, t["snake_body"], 0.94, False),
        (-5.56, 12.0, t["snake_body"], 0.80, False),
        (-5.74, 10.6, t["snake_tail"], 0.66, False),
        (-5.92, 9.2, t["snake_tail"], 0.46, False),
        (-6.10, 7.8, t["snake_tail"], 0.28, False),
    ]
    snake_segs = []
    for delay, sz, col, op, is_head in seg_specs:
        half = sz / 2.0
        eye = f'<circle cx="0" cy="0" r="2.8" fill="{t["snake_eye"]}"/>' if is_head else ""
        snake_segs.append(
            f'<g opacity="{op}"><rect x="{-half:.1f}" y="{-half:.1f}" width="{sz:.1f}" height="{sz:.1f}" rx="{sz * 0.34:.1f}" fill="{col}"/>{eye}'
            f'<animateMotion dur="{anim_dur:.0f}s" repeatCount="indefinite" begin="{delay:.2f}s" path="{motion_path}"/></g>'
        )

    months = []
    last_m = ""
    last_w = -99
    for w_idx, col in enumerate(weeks):
        first = next((d for d in col if d is not None), None)
        if first:
            m = first["date"][:7]
            if m != last_m:
                last_m = m
                if w_idx - last_w >= 3:
                    last_w = w_idx
                    mx = offset_x + w_idx * pitch
                    months.append(
                        f'<text x="{mx:.1f}" y="{pad_y - 11:.1f}" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.2">'
                        f'{esc(dt.date.fromisoformat(first["date"]).strftime("%b"))}</text>'
                    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="218" viewBox="0 0 {width} 218" role="img" aria-labelledby="sn-t sn-d">
  <title id="sn-t">Contribution Snake for {esc(data['name'])}</title>
  <desc id="sn-d">Soft coral animated snake traversing {data['total_contributions']} genuine GitHub contributions displayed in muted green cells.</desc>
  <style>
    {"".join(eat_styles)}
    @media (prefers-reduced-motion: reduce) {{
      rect {{ animation: none !important; }}
    }}
  </style>

  <rect x="1" y="1" width="{width - 2}" height="216" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1"/>
  {''.join(months)}
  {''.join(cells_svg)}
  <g>{''.join(reversed(snake_segs))}</g>

  <text x="{offset_x:.1f}" y="202" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="8.8">{data['total_contributions']} contributions in the past year · snapshot {esc(data['snapshot_date'])}</text>
  <g transform="translate({offset_x + grid_w - 110:.1f}, 193)">
    <text x="0" y="9" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="8.5">Less</text>
    <rect x="28" y="1" width="9" height="9" rx="2" fill="{t['levels'][0]}"/>
    <rect x="40" y="1" width="9" height="9" rx="2" fill="{t['levels'][1]}"/>
    <rect x="52" y="1" width="9" height="9" rx="2" fill="{t['levels'][2]}"/>
    <rect x="64" y="1" width="9" height="9" rx="2" fill="{t['levels'][3]}"/>
    <rect x="76" y="1" width="9" height="9" rx="2" fill="{t['levels'][4]}"/>
    <text x="90" y="9" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="8.5">More</text>
  </g>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Developer Canvas V4 activity SVGs.")
    parser.add_argument("--username", default="VisheshKhandal")
    parser.add_argument("--out-dir", default="assets/animations")
    parser.add_argument("--include-snake", action="store_true")
    parser.add_argument("--data-json", default="")
    parser.add_argument("--save-data-json", default="")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.data_json:
        print(f"[info] Loading telemetry snapshot from {args.data_json} ...")
        raw = json.loads(Path(args.data_json).read_text(encoding="utf-8"))
        # Normalize shape if snapshot came from an older schema.
        if "active_days" not in raw:
            raw["active_days"] = sum(1 for d in raw["days"] if d["count"] > 0)
        data = raw
    else:
        print(f"[info] Fetching live GitHub telemetry for {args.username} ...")
        data = fetch_github_data(args.username, token)

    if args.save_data_json:
        Path(args.save_data_json).write_text(json.dumps(data, indent=2), encoding="utf-8")

    for theme in ("dark", "light"):
        (out_dir / f"activity-{theme}.svg").write_text(render_activity_svg(data, theme), encoding="utf-8")
        if args.include_snake:
            (out_dir / f"snake-{theme}.svg").write_text(render_snake_svg(data, theme), encoding="utf-8")

    print(
        f"[ok] Generated V4 activity SVGs in {out_dir} "
        f"({data['total_contributions']} contribs, {data['active_days']} active days, "
        f"{data['public_repos']} repos, {data['stars']} stars, {len(data['languages'])} langs)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
