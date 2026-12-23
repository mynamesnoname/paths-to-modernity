<!-- paths-to-modernity:plan-graph:start -->
<!-- schema-version: paths-to-modernity-plan-graph-v4 -->
## Plan Management

`_aiHumanInteract/plan/` governs multi-stage work via four levels: `LT-### -> MT-### -> ST-### -> WP-###` (`schema_version: paths-to-modernity-plan-graph-v4`).
- Markdown nodes under level directories are the sole editable sources; `plan/structure/*` are generated views.
- Before architecture implementation, locate/create the governing `WP-###` (`depends_on` must be `done`) and mark it `in_progress`.
- Load the `ptm-plan` skill (or `references/plan-graph.md`) when authoring or migrating nodes.
- After edits, validate and rebuild via `ptm_build` (or `python3 -B _aiHumanInteract/plan/build_graph.py --check`).
<!-- paths-to-modernity:plan-graph:end -->
