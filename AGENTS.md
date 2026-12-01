# AGENTS.md — reliability-kernel v0.1

Fast-Path direct (0 hooks). Slow-Path: hooks run safety/Stop gates.

1. **Zero-Skip**: batch edits; skip `rk_router` on plain code. Complex: `rk_reqs.py`, `rk_state.py`, `rk_verify --brief`, `rk_judge --strict-10 --brief`, `independent-evaluator`.
2. **Black-Box**: NEVER read `rk_*.py`/`SKILL.md`; use `--brief`/`fix_hints` (`--mutate` tests).
3. **Code**: strict typing (`list[int]`, `X | None`), sorted imports, <=88 cols, `ValueError`.
4. **Vision**: UI/media/screen -> `rk_router.py --preflight --query "<task>"` ONCE (`toolbox` trusted skills/MCP), then `rk_vision.py --mode <web|image|video|watch|live|desktop> --detail <companion|foveal|text> --brief` (`--explore`,`--find`,`--act`,`--approve-desktop`).
5. **Safety**: Closed-World Tools only; block `.env`/keys/`quarantined_items`; dry-run+signoff; 2-Strikes rollback.
6. **Pointers**: `SKILL.md`, `references/compact-profile.md`, `.agents/agents/independent-evaluator.md`, `.rk/capabilities.manifest.json`.
