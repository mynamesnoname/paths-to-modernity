---
name: ptm-epistemic
description: "Use in the epistemic phase: splitting user wording into INT-### intents/concepts, clarifying material ambiguity via ask_user_question, building quick reversible prototypes, defining experiential qualities/perspectives, or comparing sibling alternatives."
---

# ptm-epistemic

## Loop Position & Tools
Step 1–3 (Epistemic). Probe existing context with `ptm_related` / `ptm_memory` before authoring `_aiHumanInteract/intent/nodes/INT-###.md`; run `ptm_build` after edits. Use `ask_user_question` for material ambiguity.

## Core Rules
- **Physical rotation over mental rotation:** when layout, interaction feel, or competing meanings are hard to judge from prose, build a fast reversible SVG/HTML/CLI prototype first.
- **Material ambiguity test:** ask the user ONLY when two reasonable readings change outcome, responsibility, acceptance, meaningful risk, or an irreversible commitment. Resolve inspectable repo facts yourself first; present 1 smallest meaningful contrast. Silence is never permission.
- **Qualities vs acceptance:** keep subjective experiential `qualities` (how it should feel/read/flow) separate from binary functional `acceptance` criteria, and pair them with concrete stakeholder `perspectives` for later isolated evaluation.
- **Variants vs alternatives:** different goals are *interpretive variants* (settle via inquiry first). Only compare *implementation alternatives* under an already shared objective, invariant set, and evaluation baseline (sibling WPs with `alternative_of`).

## `INT-###.md` Minimal Schema
Single-line JSON values in YAML-style frontmatter under `_aiHumanInteract/intent/nodes/INT-###.md`:
```yaml
---
id: "INT-001"
title: "Short intent title"
status: "draft"            # draft | active | crystallized | superseded
updated: "YYYY-MM-DD"
raw_utterance: "Verbatim user request preserved without paraphrasing"
concepts: ["domain concept 1", "domain concept 2"]
qualities: ["Experiential quality 1", "Experiential quality 2"]
perspectives: ["End user persona", "Maintainer / reviewer"]
links: ["_aiHumanInteract/intent/nodes/INT-001.md"]
---

## Intent & Boundary
What is in scope vs explicitly out of scope, plus key prototype/inquiry conclusions.
```
- Preserve `raw_utterance` verbatim so the isolated evaluator can judge deliverables against the user's original intent.
- Full reference: `references/intent-graph.md`, `inquiry.md`, `model.md`, `alternatives.md`.
