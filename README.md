# Paths to Modernity (缔造现代) — Toy Agent & Harness Adaptation Template

A minimal, zero-dependency **Toy Agent** and **Harness Adaptation Reference** distilled from the *Paths to Modernity* (PtM) governance system and `dsh-plugins/ptm-mode`.

Use this repository as:
1. A runnable, self-contained **Toy Agent Loop** (`toy_agent/`) demonstrating unified lifecycle hooks (`SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`);
2. A **Harness Adaptation Template** (`adapters/`) showing how the exact same Python core plugs into Antigravity, DeepSeek Harness (DSH), or Claude Code without duplicating business logic;
3. The canonical **single source of truth** (`SKILL.md`, `assets/`, `scripts/`, `glossary.md`) synced by downstream PtM bundles (e.g., `dsh-plugins/ptm-mode/scripts/sync_skill.py`).

---

## Repository Layout

```text
paths-to-modernity/
├── toy_agent/                   # Minimal runnable Toy Agent (Python stdlib only)
│   ├── agent.py                 # ~250 LOC agent loop (MockLLM + OpenAI-compatible API)
│   ├── lifecycle.py             # 5-event unified Harness LifecycleBus
│   ├── tools.py                 # Workspace file/bash tools + typed PtM tools
│   └── plugins/
│       ├── ptm_guard.py         # Generated-artifact guard, active state, dirty-node reminder
│       └── lexical_guard.py     # Deterministic glossary check + corpus unfamiliar-term detector
├── adapters/                    # Thin harness adaptation layers & lifecycle mapping
│   ├── README.md                # Side-by-side mapping: ToyAgent ↔ Antigravity ↔ DSH ↔ Claude Code
│   └── antigravity/hooks.json   # Ready-to-use Antigravity hook config
├── glossary.md                  # Editable word/phrase-only canonical terminology table
├── tests/                       # Offline end-to-end regression suite
└── SKILL.md / assets / scripts/ # Canonical PtM skill & engine (dsh sync_skill.py compatible)
```

---

## Quick Start (Zero Dependencies, Offline)

Run the built-in MockLLM demo (demonstrates PtM generated-file blocking, `PreToolUse` deterministic glossary autofix, and loop-safe `Stop` steering):

```bash
python3 -m toy_agent.agent --demo
```

Run the end-to-end test suite:

```bash
python3 -m unittest discover -s tests -v
```

Run with any OpenAI-compatible LLM API:

```bash
export OPENAI_API_KEY="..."
export OPENAI_BASE_URL="https://api.openai.com/v1"   # optional
export OPENAI_MODEL="gpt-4o-mini"                    # optional
python3 -m toy_agent.agent --workspace /path/to/repo --prompt "Inspect status and summarize."
```

Build / refresh the lexical familiarity index from your curated Markdown corpus:

```bash
python3 experiments/lexical-guard/lexical_guard.py build-index \
  --corpus ./SKILL.md ./references /path/to/your/notes \
  --out ./experiments/lexical-guard/corpus_index.json
```

---

## Core Design Principles

1. **Upstream prevention first**: `PreInvocation` injects a compact domain-filtered glossary slice so ~90% of turns pass on the first draft.
2. **Silent document gating (`PreToolUse`)**: Markdown/doc writes are validated before hitting disk—unambiguous `hard` glossary violations can be deterministically auto-patched (`overwrite`), while generated PtM artifacts (`structure/`, `studio/`, `.cache/`, receipts) are hard-blocked.
3. **Loop-safe post-output verification (`Stop`)**: every `Stop` hook enforces `max_retries = 1` via `continuation_active`, keeping conversational latency predictable and preventing infinite retry loops.
