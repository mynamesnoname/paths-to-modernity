"""
PtM Governance Plugin for ToyAgent (distilled from dsh-plugins/ptm-mode/hooks.js & preset.js).

Provides three deterministic runtime guards:
  1. SessionStart  : inject compact PtM five-invariants policy + active.md snapshot
  2. PreToolUse    : block direct write/edit/bash-redirection on generated PtM artifacts
  3. PostToolUse + Stop : track dirty editable `_aiHumanInteract/*.md` nodes and steer
                          one reminder if `ptm_build` was not run before turn end
"""

from __future__ import annotations

import re
from pathlib import Path

from ..lifecycle import (
    HookDecision,
    LifecycleBus,
    PostToolContext,
    PreToolContext,
    SessionContext,
    StopContext,
    StopDecision,
)

GENERATED_PATTERNS = (
    re.compile(r"(^|[/\s\"'=])_aiHumanInteract/(.+/)?structure(/|$)"),
    re.compile(r"(^|[/\s\"'=])_aiHumanInteract/studio(/|$)"),
    re.compile(r"(^|[/\s\"'=])_aiHumanInteract/hebbian/associations\.json\b"),
    re.compile(r"(^|[/\s\"'=])_aiHumanInteract/scripts/verification-status\.json\b"),
    re.compile(r"(^|[/\s\"'=])_aiHumanInteract/plan/evaluations/index\.json\b"),
    re.compile(r"(^|[/\s\"'=])_aiHumanInteract/\.cache(/|$)"),
)

BASH_MUTATION_RE = re.compile(r"(?:>>?|\btee\b|\bmv\b|\bcp\b|\brm\b|\bsed\s+-i\b)")

PTM_POLICY_SNIPPET = """[PtM Policy — Paths to Modernity (缔造现代)]
1. Silence is not permission.
2. Authorization, understanding, and evidence are orthogonal.
3. Readiness is relative to the next commitment.
4. One editable Markdown source per decision under `_aiHumanInteract/`; never hand-edit generated views (`structure/`, `studio/`, `associations.json`, `verification-status.json`, `.cache/`).
5. Keep edge provenance separate: Declared (authored) vs. Observed (AST) vs. Associative (Hebbian/embedding)."""


def is_generated_ptm_path(raw_path: str) -> bool:
    norm = raw_path.replace("\\", "/").lstrip("./")
    return any(p.search(norm) for p in GENERATED_PATTERNS)


def is_editable_ptm_source(raw_path: str) -> bool:
    norm = raw_path.replace("\\", "/").lstrip("./")
    return (
        "_aiHumanInteract/" in f"/{norm}"
        and norm.endswith(".md")
        and not is_generated_ptm_path(norm)
    )


def is_blocked_bash_mutation(command: str) -> bool:
    if "_aiHumanInteract" not in command:
        return False
    if not BASH_MUTATION_RE.search(command):
        return False
    return any(p.search(command.replace("\\", "/")) for p in GENERATED_PATTERNS)


def install_ptm_guard_plugin(bus: LifecycleBus) -> dict[str, set[str]]:
    """Attach PtM governance guards to a LifecycleBus and return live dirty-state handle."""
    dirty_by_session: dict[str, set[str]] = {}

    def on_session_start(ctx: SessionContext) -> list[str]:
        msgs = [PTM_POLICY_SNIPPET]
        active_md = ctx.workspace / "_aiHumanInteract" / "state" / "active.md"
        if active_md.exists():
            excerpt = active_md.read_text(encoding="utf-8", errors="ignore").strip()[:1200]
            if excerpt:
                msgs.append(f"[PtM Active State]\n{excerpt}")
        return msgs

    def on_pre_tool_use(ctx: PreToolContext) -> HookDecision | None:
        if ctx.tool_name in {"write_file", "edit_file"}:
            path = str(ctx.tool_args.get("path") or ctx.tool_args.get("Path") or "")
            if is_generated_ptm_path(path):
                return HookDecision(
                    decision="deny",
                    reason=(
                        f"Refused to edit generated PtM artifact `{path}`. "
                        "Edit the Markdown source under `_aiHumanInteract/` and run `ptm_build` instead."
                    ),
                )
        elif ctx.tool_name == "run_bash":
            cmd = str(ctx.tool_args.get("command") or "")
            if is_blocked_bash_mutation(cmd):
                return HookDecision(
                    decision="deny",
                    reason="Refused mutating bash command targeting generated `_aiHumanInteract/` artifact.",
                )
        return None

    def on_post_tool_use(ctx: PostToolContext) -> None:
        if ctx.error:
            return
        if ctx.tool_name == "ptm_build":
            dirty_by_session.pop(ctx.session_id, None)
            return
        if ctx.tool_name in {"write_file", "edit_file"}:
            path = str(ctx.tool_args.get("path") or ctx.tool_args.get("Path") or "")
            if is_editable_ptm_source(path):
                dirty_by_session.setdefault(ctx.session_id, set()).add(path)

    def on_stop(ctx: StopContext) -> StopDecision | None:
        dirty = dirty_by_session.get(ctx.session_id)
        if not dirty or ctx.continuation_active:
            return None
        files = ", ".join(sorted(dirty)[:5])
        return StopDecision(
            decision="continue",
            reason=(
                f"[PtM Guard] Editable source node(s) modified ({files}) without running `ptm_build`. "
                "Run `ptm_build` so generated views and indexes stay fresh."
            ),
        )

    bus.on_session_start(on_session_start)
    bus.on_pre_tool_use(on_pre_tool_use)
    bus.on_post_tool_use(on_post_tool_use)
    bus.on_stop(on_stop)
    return dirty_by_session
