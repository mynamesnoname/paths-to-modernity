# Harness Adaptation Map

`toy_agent/` defines a minimal **5-event lifecycle contract** (`toy_agent/lifecycle.py`).
When porting Paths to Modernity (缔造现代) or `lexical_guard` to any concrete Agent harness, keep the core Python logic untouched and map only these 5 seams:

| ToyAgent Event | Antigravity (`hooks.json`) | DSH (`dsh-plugins/ptm-mode`) | Claude Code (`settings.json`) | Primary Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| `SessionStart` | `SessionStart` (`injectSteps`) | `preset.js` (`ptm:policy` + `ptm:state`) | `SessionStart` | Inject five invariants + active state snapshot |
| `PreInvocation` | `PreInvocation` (`invocationNum == 1`) | `preset.js` dynamic prompt slice | `UserPromptSubmit` | Inject domain-filtered glossary constraints before generation |
| `PreToolUse` | `PreToolUse` (`deny` / `overwrite`) | `hooks.js` (`ctx.tools.guard`) | `PreToolUse` (exit 2 / JSON) | Block generated PtM overwrites; gate or autofix `.md` writes |
| `PostToolUse` | `PostToolUse` | `hooks.js` (`tools/result`) | `PostToolUse` | Track dirty editable `_aiHumanInteract/*.md` nodes; clear on `ptm_build` |
| `Stop` | `Stop` (`decision: "continue"`, check `continuationActive`) | `hooks.js` (`agent/turn-stopping` single `steer` + `session/event` episodic log) | `Stop` (`stop_hook_active`) | Single-retry steering for unbuilt dirty nodes or hard lexical violations; silent episodic logging |

## Adaptation Checklist

1. **Zero business logic in adapters**: adapters only translate stdin/stdout JSON or host events into calls to `toy_agent/plugins/` or `scripts/ptm.py`.
2. **Loop guard is mandatory**: every `Stop` adapter must inspect the host's continuation flag (`continuationActive` / `stop_hook_active` / `remindedTurns`) so a hook never forces > 1 retry per turn.
3. **Single source of truth**: `SKILL.md`, `glossary.md`, `assets/`, and `scripts/` stay in one place so downstream bundles (such as `dsh-plugins/ptm-mode/scripts/sync_skill.py`) sync with zero drift.
