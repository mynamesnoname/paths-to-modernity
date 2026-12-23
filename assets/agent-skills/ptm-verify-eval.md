---
name: ptm-verify-eval
description: "Use at completion or checkpoints to run deterministic formal tests with SHA-256 receipts (ptm_verify), dispatch an isolated perspective subagent for experiential quality critique (ptm_eval), or inspect AST module hubs/cycles (ptm_status, ptm_related)."
---

# ptm-verify-eval

## Loop Position & Tools
Step 6 (Dual-Track Verification & Evaluation). Formal pass/fail and substantive experiential quality are strictly separate tracks.

## Track 1: Formal Verification (`ptm_verify`)
Run the project's test command through `ptm_verify({ cmd: "...", strict: true })`:
- Records deterministic pass/fail counts + SHA-256 hashes of covered source/test files in `_aiHumanInteract/scripts/verification-status.json`.
- Any subsequent edit to a covered file automatically marks affected `SPEC`/`WP` nodes `stale` until `ptm_verify` is re-run.
- Run `ptm_verify` + `ptm_build` once after edits settle rather than back-to-back on partial edits.

## Track 2: Isolated Substantive Evaluation (`subagent` + `ptm_eval`)
**Never self-certify subjective `Intent.qualities` in the implementing trace.**
1. Spawn an isolated `subagent` (`ptm-evaluator` or clean `research`/`browser` subagent) passing ONLY:
   - The `INT-###` `raw_utterance` and `qualities`
   - Standing `SPEC-###` guardrails
   - The runnable artifact / URL / files to inspect (do NOT leak coding rationale or self-justification).
2. Persist the subagent's independent verdict via `ptm_eval`:
   - `verdict`: `"pass" | "concerns" | "fail" | "winner" | "rejected"`
   - `evaluator`: subagent perspective label (e.g., `"ptm-evaluator"`)
   - `summary`, `findings`, `linked_intents`, `linked_specs`, `linked_plans`, `target_refs`
   - Writes `_aiHumanInteract/plan/evaluations/EVAL-###.md` and updates `evaluations/index.json`.

## AST Scripts Graph (`Observed` Edges)
- `ptm_build` scans repository AST imports/calls into `_aiHumanInteract/scripts/structure/graph.json` (PageRank hubs, cycles, `planned_missing` files).
- Inspect via `ptm_status` or `ptm_related`. Keep `Observed` AST edges distinct from `Declared` plan links and `Associative` Hebbian synapses.
- Full reference: `references/verification-and-evaluation.md`, `scripts-graph.md`.
