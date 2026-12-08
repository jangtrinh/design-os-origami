# Claude Code Project Guide (`CLAUDE.md`)

Follow `.project-agent.md` and `AGENTS.md` on every task in this repository.

## Quick Verification Commands
```bash
# 1. Pure-stdlib unit suite (isolated mode compatible)
PYTHONPATH=src:tests python3 -B -m unittest discover -s tests -v

# 2. Skill contract, host bundle parity, and repository self-check
python3 -B scripts/skill_contract.py --check
python3 -B scripts/sync_host_bundles.py --check
python3 scripts/self_check.py

# 3. Knowledge digest verification
PYTHONPATH=.:src:tests python3 -B -m unittest test_knowledge_index test_skill_shape
```

## Key Operational Rules
- **Runtime 1 Isolation**: `src/origami_cad/` must stay 100% Python stdlib (`dependencies = []`), `<= 200` lines per module, zero `bpy`/`numpy`/`pydantic` imports.
- **Runtime 2 Studio Bridge**: Keep Blender 5.2+ Cycles / MaterialX / glTF 2.0 scripts under `scripts/studio_bridge/` and skill instructions in `skills/es-origami-studio/SKILL.md` (outside `skills/es-origami-cad/`, mirrored alongside it in host bundles). Never apply FDM 3D-print checks to sheet packaging.
- **Role Agents**: Follow `.agents/agents/origami-cad-engineer.md` (Runtime 1 CAD/102-specimen exports) and `.agents/agents/origami-studio-director.md` (Runtime 2 Blender/sanitizer).
- **Local Docs Server**: Use port range `4100–4999` only (e.g., `python3 -m http.server 4120 --directory docs`).
- **Clean-Room & Honest Handover**: Zero proprietary catalog/book artwork or prose leaks; always report `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` unless physically tested.
