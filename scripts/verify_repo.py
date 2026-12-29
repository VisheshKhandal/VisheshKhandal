#!/usr/bin/env python3
"""Validate Developer Canvas V4 SVGs, README compliance, unused assets & workflow safety."""

from __future__ import annotations

import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
ERRORS: list[str] = []
WARNINGS: list[str] = []

FORBIDDEN_PHRASES = (
    "product builder",
    "product engineer",
    "software architect",
    "ai engineer",
    "dsa expert",
    "365 days",
    "leetcode milestone",
    "currently building upwrite",
    "command center",
    "modern developer studio",
    "cmd-center",
    "sys.online",
    "sys.core",
)


def check_svgs() -> tuple[int, int, set[str]]:
    svgs = sorted((ROOT / "assets").rglob("*.svg"))
    if not svgs:
        ERRORS.append("No SVG files found under assets/.")
        return 0, 0, set()
    total_bytes = 0
    all_rels: set[str] = set()
    for svg in svgs:
        raw = svg.read_text(encoding="utf-8")
        size = svg.stat().st_size
        total_bytes += size
        rel = "./" + svg.relative_to(ROOT).as_posix()
        all_rels.add(rel)
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            ERRORS.append(f"Invalid XML in {rel}: {exc}")
            continue
        if "viewBox" not in root.attrib:
            ERRORS.append(f"Missing viewBox in {rel}")
        low = raw.lower()
        for bad in ("<script", "<foreignobject", "@import"):
            if bad in low:
                ERRORS.append(f"Forbidden token '{bad}' in {rel}")
        if re.search(r'(?:href|src)\s*=\s*["\']?\s*javascript:', low):
            ERRORS.append(f"Forbidden javascript: URI in {rel}")
        for m in re.finditer(r'(?:href|xlink:href)\s*=\s*["\'](https?://[^"\']+)["\']', raw):
            ERRORS.append(f"External URL inside SVG {rel}: {m.group(1)}")
        for phrase in FORBIDDEN_PHRASES:
            if phrase in low:
                ERRORS.append(f"Forbidden phrase '{phrase}' in {rel}")
        if size > 150_000:
            WARNINGS.append(f"Large SVG ({size:,} bytes): {rel}")
    return len(svgs), total_bytes, all_rels


def check_readme(all_svgs: set[str]) -> None:
    readme = ROOT / "README.md"
    if not readme.is_file():
        ERRORS.append("README.md is missing.")
        return
    text = readme.read_text(encoding="utf-8")
    low = text.lower()

    for phrase in FORBIDDEN_PHRASES:
        if phrase in low:
            ERRORS.append(f"Forbidden phrase '{phrase}' in README.md")

    for placeholder in ("TODO", "TBD", "INSERT_", "YOUR_USERNAME", "example.com", "linkedin.com/in/your", "leetcode.com/u/your"):
        if placeholder.lower() in low:
            WARNINGS.append(f"Potential placeholder '{placeholder}' in README.md")

    referenced = set(re.findall(r'(?:src|srcset)="(\./[^"]+)"', text))
    if not referenced:
        ERRORS.append("No local asset references found in README.md")
    for rel in sorted(referenced):
        if not (ROOT / rel.lstrip("./")).is_file():
            ERRORS.append(f"Broken local asset in README.md: {rel}")

    for rel in sorted(all_svgs - referenced):
        ERRORS.append(f"Unused/obsolete SVG asset not referenced in README.md: {rel}")

    for m in re.finditer(r"<img\b[^>]*>", text):
        tag = m.group(0)
        alt_m = re.search(r'\balt="([^"]*)"', tag)
        if not alt_m or not alt_m.group(1).strip():
            ERRORS.append(f"<img> missing alt text: {tag[:80]}")

    for i, block in enumerate(re.findall(r"<picture>.*?</picture>", text, flags=re.DOTALL), 1):
        if "prefers-color-scheme: dark" not in block or "prefers-color-scheme: light" not in block:
            WARNINGS.append(f"<picture> block #{i} missing dark or light media query.")

    for bad in ("<script", "<style", "<iframe", "<object"):
        if bad in low:
            ERRORS.append(f"Disallowed HTML tag '{bad}' in README.md")


def check_workflow() -> None:
    wf = ROOT / ".github" / "workflows" / "update-assets.yml"
    if not wf.is_file():
        ERRORS.append("Missing workflow .github/workflows/update-assets.yml")
        return
    raw = wf.read_text(encoding="utf-8")
    if "\t" in raw:
        ERRORS.append("Workflow YAML contains tabs.")
    for required in ("workflow_dispatch:", "schedule:", "permissions:", "contents: read", "contents: write", "output", "generate_activity.py"):
        if required not in raw:
            ERRORS.append(f"Workflow missing expected entry: {required}")
    for m in re.finditer(r"uses:\s*([^\s#]+)", raw):
        if not re.search(r"@[0-9a-f]{40}$", m.group(1)):
            ERRORS.append(f"Action not pinned to 40-char SHA: {m.group(1)}")
    for secret_pat in (r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"sk-[A-Za-z0-9]{20,}"):
        if re.search(secret_pat, raw):
            ERRORS.append("Potential hardcoded secret in workflow YAML.")


def main() -> int:
    count, total_bytes, all_svgs = check_svgs()
    check_readme(all_svgs)
    check_workflow()

    print(f"[check] Verified {count} SVGs ({total_bytes / 1024:.1f} KB total).")
    if WARNINGS:
        print(f"[warn] {len(WARNINGS)} warning(s):")
        for w in WARNINGS:
            print(f"  - {w}")
    if ERRORS:
        print(f"[fail] {len(ERRORS)} error(s):")
        for e in ERRORS:
            print(f"  - {e}")
        return 1
    print("[ok] All Developer Canvas V4 checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
