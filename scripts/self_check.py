#!/usr/bin/env python3
"""self_check.py — Deterministic offline self-check for design-os-origami."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_JSON = (
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    ".factory-plugin/plugin.json",
    ".factory-plugin/marketplace.json",
    ".grok-plugin/marketplace.json",
)

REQUIRED_FILES = (
    "README.md",
    "LICENSE",
    "PRIVACY.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "CHANGELOG.md",
    "llms.txt",
    "docs/cookbook.md",
    "commands/doctor.md",
    "prompts/doctor.md",
    "skills/es-origami-cad/SKILL.md",
    "skills/es-origami-studio/SKILL.md",
    "scripts/studio_bridge/render_carton.py",
    "scripts/studio_bridge/sanitize_delivery_assets.py",
    ".agents/agents/origami-cad-engineer.md",
    ".agents/agents/origami-studio-director.md",
)

PYTHON_SCRIPTS = (
    "scripts/studio_bridge/render_carton.py",
    "scripts/studio_bridge/sanitize_delivery_assets.py",
)


def main() -> int:
    issues: list[str] = []
    for rel in REQUIRED_JSON:
        p = ROOT / rel
        if not p.is_file():
            issues.append(f"missing JSON manifest: {rel}")
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                issues.append(f"manifest is not a JSON object: {rel}")
        except Exception as exc:
            issues.append(f"invalid JSON in {rel}: {exc}")

    for rel in REQUIRED_FILES:
        p = ROOT / rel
        if not p.is_file() or p.stat().st_size == 0:
            issues.append(f"missing or empty required file: {rel}")

    for rel in PYTHON_SCRIPTS:
        p = ROOT / rel
        if p.is_file():
            try:
                compile(p.read_text(encoding="utf-8"), rel, "exec")
            except SyntaxError as exc:
                issues.append(f"syntax error in {rel}: {exc}")

    for slug in ("es-origami-cad", "es-origami-studio"):
        skill = ROOT / "skills" / slug / "SKILL.md"
        if not skill.is_file() or skill.stat().st_size == 0:
            issues.append(f"missing skills/{slug}/SKILL.md")

    if issues:
        for item in issues:
            print(f"FAIL: {item}", file=sys.stderr)
        return 1

    print("ok: design-os-origami self-check passed (es-origami-cad, es-origami-studio)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
