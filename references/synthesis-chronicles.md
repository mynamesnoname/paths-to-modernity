# Stage & Topic Synthesis Chronicles (`SYN-###` · 阶段性知识固定与认知结晶)

`_aiHumanInteract/syntheses/SYN-###.md` fills the structural middle layer of **Paths to Modernity (缔造现代)** between:

1. **Atomic operational graph nodes** (`INT-###`, `SPEC-###`, `LT/MT/ST/WP-###`, `KD-###`, `EVAL-###`, `SCR:*`), which record fine-grained states and edges; and
2. **Compressed agent-recovery pointers** (`THR-###` 1-line SQLite capsules, `_aiHumanInteract/state/active.md`, and the `AGENTS.md` portrait), which optimize token-efficient resume for agents but strip away genetic narrative.

Without a dedicated synthesis chronicle, a project retains *what* rules and code exist (`Tatsachen`), while losing *how and why* an initially vague problem transformed through prototypes, surprises, and trade-offs into settled architecture (**Husserl's *Sinnesgenesis* / *Rückfrage***) and depriving the human owner of coherent lived understanding (**Benjamin's *Erfahrung***).

---

## Philosophical & Architectural Guardrails

1. **Dual Trigger Modes (Never Auto-Spammed on Routine Edits):**
   - **Milestone Boundary (`milestone_boundary`):** Triggered at genuine meaning boundaries — completing a `MT-###` / `ST-###` stage, resolving a cluster of `KD-###` bookmarks, or pivoting architecture after an `EVAL-###` surprise. Do **not** auto-generate chronicles after routine single-WP edits (avoiding Simmelian noise).
   - **User-Directed On-Demand (`user_directed`):** Whenever the human owner commands the agent to summarize or consolidate a **specific topic, question, plan subtree, node set, or dialogue thread**, run `ptm.py synthesis pack` to gather cross-graph + episodic evidence, then author `SYN-###.md` recording the user's verbatim scope in `user_prompt`.
   - **Knowledge-Debt Reckoning (`kd_reckoning`):** Dedicated periodic or user-requested audit contrasting resolved vs. still-open `KD-###` boundaries.
2. **Preventing *Automatic Endorsement* (`draft` vs. `endorsed`):**
   - Following Extended Mind sovereignty (*Authorization ⊥ Understanding*), agent-scaffolded syntheses default to `status: "draft"`.
   - A synthesis transitions to `status: "endorsed"` only when co-authored/reviewed and explicitly confirmed by the decision owner via `ptm.py synthesis endorse <repo> SYN-### --note "..."`, which also reinforces Hebbian co-activation synapses across all consolidated nodes.
3. **Explicit Debt Reckoning (`resolved_kd_refs` vs. `open_kd_refs`):**
   - Smooth AI summaries (*Das Glatte*) disguise provisional compromises as settled truth. Every `SYN-###` separates `resolved_kd_refs` (`affirmed` / `rejected`) from `open_kd_refs` (`open`), and `ptm.py build` continuously checks live `KD-###` statuses to surface `drift_warnings` whenever an open boundary later resolves or reopens.

---

## Directory Layout & Source of Truth

- **Editable Markdown Chronicles:** `_aiHumanInteract/syntheses/SYN-###.md`
- **Generated Views (never hand-edit):**
  - `_aiHumanInteract/syntheses/structure/index.json` (`schema_version: "paths-to-modernity-synthesis-v1"`)
  - `_aiHumanInteract/syntheses/structure/graph.md` (Mermaid timeline + Debt Reckoning summary table)
  - `_aiHumanInteract/syntheses/structure/graph.canvas` (Obsidian JSON Canvas v1.0 embedding `SYN-###.md` file cards + *Sinnesgenesis* & *Debt Reckoning* satellite cards)
- **Studio Canvas & Reader (`_aiHumanInteract/studio/index.html`):**
  - **`0 · 三层总览` Stratum-0 Chronicle Frieze:** Top chronological frieze cards above the Epistemic layer; hovering or clicking illuminates golden-bronze cross-stratum constellation beams without cluttering the idle overview.
  - **`6 · 阶段志展板` Dedicated Lens (shortcut `6`):** Full-size `496×456` Archival Dossier Plates directly rendering *Origin → Pivotal Shifts → Crystallized Conclusions → Debt Reckoning* on the pan/zoom canvas.
  - **`📚 卷宗侧栏` Drawer & `⌘K` Search:** Side-by-side full Markdown reader from any lens.

---

## Front-Matter Schema (`paths-to-modernity-synthesis-v1`)

Each `SYN-###.md` file uses single-line JSON-encoded YAML-style front matter (`---`):

| Field | Type | Required | Description |
|---|---|---|---|
| `schema_version` | string | yes | `"paths-to-modernity-synthesis-v1"` |
| `id` | string | yes | `SYN-###` (must match filename `SYN-###.md`) |
| `title` | string | yes | Human-readable chronicle title |
| `kind` | enum | yes | `"stage_milestone" \| "topic_synthesis" \| "kd_reckoning" \| "epistemic_pivot"` |
| `status` | enum | yes | `"draft" \| "endorsed" \| "superseded"` (defaults to `"draft"`) |
| `trigger_mode` | enum | yes | `"user_directed" \| "milestone_boundary" \| "kd_reckoning"` |
| `user_prompt` | string \| null | no | Verbatim user topic/scope instruction when `trigger_mode == "user_directed"` |
| `updated` | `YYYY-MM-DD` | yes | Last modified ISO date |
| `endorsed_date` | `YYYY-MM-DD` \| null | no | Date of explicit owner endorsement |
| `endorsement_note` | string \| null | no | Owner's confirmation or revision note |
| `summary` | string | yes | 1–3 sentence core takeaway |
| `origin_question` | string | yes | Original problem or vague intuition (*Urstiftung*) |
| `pivotal_shifts` | `list[str]` | yes | Key interpretive shifts, prototype findings, or falsified assumptions |
| `crystallized_conclusions` | `list[str]` | yes | Settled architectural judgments and standing `SPEC-###` rules |
| `open_horizons` | `list[str]` | yes | Consciously deferred questions and remaining boundaries |
| `intent_refs` | `list[str]` | yes | Linked `INT-###` IDs |
| `spec_refs` | `list[str]` | yes | Linked `SPEC-###` IDs |
| `plan_refs` | `list[str]` | yes | Linked `LT/MT/ST/WP-###` IDs |
| `resolved_kd_refs` | `list[str]` | yes | `KD-###` bookmarks resolved (`affirmed` or `rejected`) in this scope |
| `open_kd_refs` | `list[str]` | yes | `KD-###` bookmarks remaining `open` (disjoint from `resolved_kd_refs`) |
| `eval_refs` | `list[str]` | yes | Linked `EVAL-###` critiques |
| `script_refs` | `list[str]` | yes | Governed repo-relative script paths |
| `thread_refs` | `list[str]` | yes | Disentangled `THR-###` episodic dialogue threads |
| `supersedes` | `list[str]` | yes | Earlier `SYN-###` IDs replaced by this chronicle |

---

## CLI Workflow (`scripts/ptm.py synthesis`)

### 1. User-Commanded Topic / Scope Consolidation

When the user asks to summarize a specific topic, module area, or stage (e.g., *"请把我们关于 PK-### 跨会话寻址和事件溯源边界的讨论总结固定下来"*):

```bash
# Step 1: Assemble cross-graph + episodic Sinnesgenesis dossier (Dual-Path Hebbian + SQLite spans + KD split)
python3 -B scripts/ptm.py synthesis pack /path/to/repo \
  --topic "跨会话谱峰标识 PK-### 存储演进与事件溯源边界"

# You can also scope by Plan subtree, explicit nodes, or threads:
python3 -B scripts/ptm.py synthesis pack /path/to/repo \
  --scope MT-001 --nodes INT-001,KD-002 --threads THR-001,THR-003
```

Then author the `SYN-###.md` chronicle (defaulting to `status: "draft"` so the human owner can inspect or refine it before endorsement):

```bash
# Step 2: Scaffold structured SYN-###.md chronicle (with optional --auto-from-pack prefill)
python3 -B scripts/ptm.py synthesis scaffold /path/to/repo \
  --title "专题认知结晶：PK-### 跨会话寻址与事件溯源边界" \
  --trigger-mode user_directed \
  --user-prompt "请把我们关于 PK-### 跨会话寻址和事件溯源边界的讨论总结固定下来" \
  --kind topic_synthesis \
  --summary "统一全栈标准词 PeakHandle (SPEC-002) 并落地轻量键值存储 (WP-004)，将高锁定成本的事件溯源留在 KD-002 观察。" \
  --origin-question "如何跨周稳定共指同一谱峰，同时避免过早锁定复杂事件溯源架构？" \
  --shifts "终结同义混名确立 PeakHandle (SPEC-002);采用最小可逆字典快照隔离迁移风险 (WP-004 vs WP-005)" \
  --conclusions "前后端统一采用 PK-### 寻址;单人场景键值快照已通过回归测试" \
  --open-horizons "多人并发标注冲突出现时触发 KD-002 重审" \
  --auto-from-pack
```

### 2. Human Review & Explicit Endorsement

Once the owner reviews and confirms the synthesis:

```bash
python3 -B scripts/ptm.py synthesis endorse /path/to/repo SYN-002 \
  --note "已确认结论与 KD-002 重审边界准确无误"
```

Endorsing marks `status: "endorsed"`, transitions any `supersedes` chronicles to `"superseded"`, reinforces Hebbian co-activation weights across all linked `INT/SPEC/PLAN/KD/SCR` nodes, and refreshes Studio HTML.

### 3. Inspecting Chronicles

```bash
python3 -B scripts/ptm.py synthesis list /path/to/repo
python3 -B scripts/ptm.py synthesis show /path/to/repo SYN-001
```
