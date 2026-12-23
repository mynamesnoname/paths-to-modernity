---
name: ptm-plan
description: "Use when bootstrapping (_aiHumanInteract/plan/), authoring, decomposing, updating, or migrating Plan Graph v4 nodes (LT-### -> MT-### -> ST-### -> WP-###)."
---

# ptm-plan

## Loop Position & Tools
Step 5 (Pragmatic Planning). Use `ptm_init` to bootstrap a repo, `write`/`edit` to author Markdown nodes under `_aiHumanInteract/plan/<level>/`, and `ptm_build` to validate and rebuild `structure/*` + `studio/index.html`. Never hand-edit `structure/`.

## Hierarchy & IDs
Exactly four levels, globally unique zero-padded immutable IDs:
`long-term/LT-###.md` (`parent: null`) → `mid-term/MT-###.md` → `short-term/ST-###.md` → `work-package/WP-###.md`.
Every active non-WP node must decompose down to at least one WP.

## Required Node Frontmatter (single-line JSON values)
```yaml
---
id: "WP-001"
title: "Coherent outcome title"
level: "work-package"      # long-term | mid-term | short-term | work-package
status: "ready"            # proposed | ready | in_progress | blocked | done | superseded
updated: "YYYY-MM-DD"
parent: "ST-001"           # null only for long-term
depends_on: []
enables: []
objective: "One-sentence outcome"
deliverables: ["Concrete deliverable 1"]
acceptance: ["Verifiable criterion 1"]
links: ["_aiHumanInteract/plan/work-package/WP-001.md", "src/target.js"]
evidence: []
---
```
- **Optional fields** (omit if unused): `validates`, `supersedes`, `conflicts_with`, `context` (`{problem, invariants, constraints, non_goals, success_signals}`), `qualities`, `tradeoffs`, `perspectives`, `source_requirement` (must also be in `links`), `approach`, `alternative_of`.
- **WP required body sections:** `## Objective`, `## Planned work`, `## Decisions`, `## Completion`, `## Evidence`.

## Lifecycle & Validation Rules
- `depends_on` prerequisites must be `done` before a node becomes `in_progress` or `done`.
- `links` must be repo-relative (no `..`) or `external:<uri>` and include the node's own path + at least one code/test/doc/eval target.
- Every path in `evidence` MUST also appear in `links` (in all statuses). For `done`/`superseded`, all `links` and `evidence` paths must exist on disk (or be `external:<uri>`).
- Mark an ancestor `done` only when all descendant WPs are `done` or evidenced `superseded`.
- Controlled alternatives: sibling WPs sharing `objective`, invariants, and `source_requirement`, with distinct `approach` and `alternative_of`.
- Full reference: `references/plan-graph.md`.
