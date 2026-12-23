---
name: ptm-memory-synthesis
description: "Use when searching past dialogue Spans/Threads (ptm_memory), querying Dual-Path Hebbian associative memory (ptm_related), or packing, drafting, and endorsing Stage/Topic Synthesis Chronicles (SYN-###) via ptm_synthesis."
---

# ptm-memory-synthesis

## Loop Position & Tools
Steps 1, 5, 7–8 (Cross-Session Memory & Crystallization). Tools: `ptm_memory`, `ptm_related`, `ptm_synthesis`, `ptm_build`.

## Episodic Memory (`ptm_memory`)
Completed top-level turns are silently ingested into `_aiHumanInteract/.cache/memory.sqlite` (`Turn -> Span -> Thread`).
- `ptm_memory({ action: "search", query: "..." })` — retrieve past dialogue nuances across topic switches.
- `ptm_memory({ action: "threads" })` / `show` — inspect disentangled virtual threads (`THR-###`).
- `ptm_memory({ action: "fold", thread_id: "THR-###", capsule: "1-line settled summary" })` — compress a crystallized thread.
- `ptm_memory({ action: "context" })` — inspect active unfolded threads + folded capsules.

## Hebbian Dual-Path Retrieval (`ptm_related`)
- `ptm_related({ query: "..." })` or `{ node_id: "..." }` — combines semantic embeddings (local MLX or OpenAI-compatible API, strictly isolated per `effective_model_id` in SQLite) with Hebbian spreading activation across all 5 graphs.
- `ptm_build({ with_portrait: true })` refreshes Hebbian synapses, `studio/index.html`, and the `AGENTS.md` Recovery Portrait.
- `Associative` edges never overwrite `Declared` or `Observed` edges.

## Stage & Topic Synthesis Chronicles (`ptm_synthesis` -> `SYN-###.md`)
Use ONLY on two genuine triggers (never auto-spam on routine single-WP edits):
1. **`milestone_boundary`** — MT/ST completion, KD reckoning, or epistemic pivot.
2. **`user_directed`** — user explicitly asks to consolidate a chosen topic/question/scope (record verbatim `user_prompt`).

Workflow:
1. `ptm_synthesis({ action: "pack", topic: "...", user_prompt: "...", scope: [...], nodes: [...], threads: [...] })` — gather cross-graph + episodic evidence bundle.
2. `ptm_synthesis({ action: "scaffold", title: "...", trigger_mode: "...", auto_from_pack: true, summary: "...", origin_question: "...", shifts: [...], conclusions: [...], open_horizons: [...], resolved_kds: [...], open_kds: [...] })` — creates `_aiHumanInteract/syntheses/SYN-###.md` with **`status: "draft"`** (always separate `resolved_kds` from `open_kds`).
3. **Anti-auto-endorsement:** present the draft to the owner; call `ptm_synthesis({ action: "endorse", syn_id: "SYN-###", note: "..." })` ONLY after explicit owner confirmation.
4. Run `ptm_build` to regenerate `syntheses/structure/{index.json,graph.md,graph.canvas}` and Studio Lens 6 (`6 · 阶段志展板`).
- Full reference: `references/episodic-memory.md`, `hebbian-memory.md`, `synthesis-chronicles.md`.
