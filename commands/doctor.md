---
description: Diagnose DESIGN:OS Origami CAD installation, plugin manifests, skill files, and local verification gates
allowed-tools: Bash, Read, Glob
---

# `design-os-origami` `/doctor` Diagnostics

Run a read-only diagnostic check of the `design-os-origami` installation and repository health. Do **not** modify, create, or delete any files during this check.

## Steps

1. **Run the deterministic self-check script** when inside a `design-os-origami` checkout:
   ```bash
   python3 scripts/self_check.py
   ```
2. **Check installed skill locations** across active agent harnesses (`es-origami-cad` and optional `es-origami-studio`):
   - Claude Code: `~/.claude/skills/es-origami-cad/SKILL.md`, `~/.claude/skills/es-origami-studio/SKILL.md`, or `.claude-plugin/marketplace.json`
   - OpenAI Codex: `~/.codex/skills/es-origami-cad/SKILL.md`, `~/.codex/skills/es-origami-studio/SKILL.md`, or `.codex-plugin/plugin.json`
   - Gemini CLI / Antigravity: `~/.gemini/skills/es-origami-cad/SKILL.md`, `~/.gemini/skills/es-origami-studio/SKILL.md`
   - Grok Build: `.grok-plugin/marketplace.json` / `bundles/grok-build/plugin.json`
   - Cross-agent `.agents`: `~/.agents/skills/es-origami-cad/SKILL.md`, `~/.agents/skills/es-origami-studio/SKILL.md`, and checkout `.agents/agents/`
3. **Report a concise health table** covering:
   - Manifest integrity (`.claude-plugin`, `.codex-plugin`, `.agents/plugins`, `.factory-plugin`, `.grok-plugin`)
   - Canonical skills (`skills/es-origami-cad/SKILL.md`, `skills/es-origami-studio/SKILL.md`) and 102-specimen catalog (`docs/assets/specimens/index.json`)
   - Trust & privacy governance (`PRIVACY.md`, `SECURITY.md`, `LICENSE`)
   - Domain command readiness (`python3 -B scripts/skill_contract.py --check && python3 -B scripts/sync_host_bundles.py --check`) and Runtime 2 bridge syntax (`scripts/studio_bridge/render_carton.py`, `sanitize_delivery_assets.py`)
