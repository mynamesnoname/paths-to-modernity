---
name: ptm-spec-kd
description: "Use when crystallizing standing invariants/glossary/standards/contracts (SPEC-###) or running 3-way triage on 1-5 consequential technical choices and managing Knowledge Debt (KD-###) via ptm_triage, ptm_impact, and ptm_kd_resolve."
---

# ptm-spec-kd

## Loop Position & Tools
Step 4–5 & 7. Use `ask_user_question` + `ptm_triage` before pragmatic coding; run `ptm_impact` before amending enforced specs or rejecting a KD; resolve matured bookmarks with `ptm_kd_resolve`; run `ptm_build` after manual edits.

## Standing Specs (`_aiHumanInteract/specs/nodes/SPEC-###.md`)
Promote durable rules that outlive individual work packages into `SPEC-###.md`:
```yaml
---
id: "SPEC-001"
title: "Short rule title"
kind: "invariant"          # invariant | glossary | standard | contract
status: "enforced"         # draft | enforced | deprecated
updated: "YYYY-MM-DD"
rule: "Clear Do / Do NOT constraint or contract statement"
rationale: "Why this rule exists"
glossary_term: "Canonical term (glossary only)"
forbidden_aliases: ["Alias 1", "Alias 2"]
links: ["_aiHumanInteract/specs/nodes/SPEC-001.md", "path/to/enforcing_test"]
---

## Verification & Notes
How this spec is verified or enforced.
```
- Always run `ptm_impact({ kind: "spec", target_id: "SPEC-###" })` before modifying an `enforced` spec.
- Link at least one test or code target so `ptm_verify` can track SHA-256 verification status.

## 3-Way Triage & Knowledge Debt (`KD-###`)
Before writing production code for a new pragmatic scope, declare **1–5 consequential technical choices** (each with: `technique`, `role`, `cost_if_wrong`, `reversibility`) and ask the user to classify each via `ask_user_question`:
1. **`adopt_now` (`understood`)** — owner understands and approves immediate adoption.
2. **`defer_as_kd` (`deferred`)** — owner authorizes proceeding now while recording a `KD-###` bookmark with a concrete revisit trigger (e.g., before milestone/release).
3. **`reject_and_reorganize` (`rejected`)** — owner rejects the technique; run `ptm_impact` and reorganize the affected plan/spec nodes before coding.

Persist decisions with `ptm_triage` (never hand-edit `knowledge-debt/structure/`). When a deferred bookmark matures, settle it via `ptm_kd_resolve`.
- **Invariant:** A `KD-###` bookmark records a gap in understanding; it NEVER widens authorized scope or replaces tests.
- Full reference: `references/spec-graph.md`, `knowledge-debt.md`.
