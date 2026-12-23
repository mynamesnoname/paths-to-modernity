"""
Lexical Guard Plugin for ToyAgent (plus reusable CLI engine).

Three-layer lexical readability guard:
  1. PreInvocation : inject compact glossary slice on first invocation
  2. PreToolUse    : gate or deterministically autofix Markdown/text writes
  3. Stop          : loop-safe post-output verification for hard glossary violations
                     or extreme unexplained jargon density
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Reuse the standalone zero-dependency checker module so there is one source of truth
import sys

_EXPERIMENTS_DIR = Path(__file__).resolve().parents[2] / "experiments" / "lexical-guard"
if str(_EXPERIMENTS_DIR) not in sys.path:
    sys.path.insert(0, str(_EXPERIMENTS_DIR))

from lexical_guard import (  # noqa: E402
    GlossaryEntry,
    apply_hard_autofix,
    build_corpus_index,
    check_text,
    format_prompt_glossary,
    parse_glossary,
)

from ..lifecycle import (  # noqa: E402
    HookDecision,
    LifecycleBus,
    PreInvocationContext,
    PreToolContext,
    StopContext,
    StopDecision,
)

DOC_EXTENSIONS = {".md", ".markdown", ".txt", ".mdx"}
MIN_STOP_UNITS = 120


def _load_index(index_path: Path | None) -> dict[str, Any] | None:
    if not index_path or not index_path.exists():
        return None
    try:
        return json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _format_feedback(report: dict[str, Any]) -> str:
    lines = ["[Lexical Guard] Please revise before finalizing:"]
    for v in report["glossary_violations"]:
        if v["mode"] == "hard":
            lines.append(
                f"- Glossary MUST: replace `{v['avoid']}` with `{v['canonical']}` (L{v['line']})"
            )
    warns = [u for u in report["unfamiliar_terms"] if u["severity"] == "warn"]
    if warns:
        sample = ", ".join(f"`{u['term']}`" for u in warns[:6])
        lines.append(
            f"- Unfamiliar/coined terms (0 hits in user corpus): {sample}. "
            "Use plain phrasing or add a brief parenthetical gloss."
        )
    return "\n".join(lines)


def install_lexical_guard_plugin(
    bus: LifecycleBus,
    glossary_path: Path,
    index_path: Path | None = None,
    domains: set[str] | None = None,
    autofix: bool = True,
) -> None:
    """Attach 3-layer Lexical Guard hooks to a ToyAgent LifecycleBus."""

    def on_pre_invocation(ctx: PreInvocationContext) -> list[str]:
        if ctx.invocation_num != 1 or not glossary_path.exists():
            return []
        glossary, _ = parse_glossary(glossary_path)
        snippet = format_prompt_glossary(glossary, domains=domains)
        return [snippet] if snippet else []

    def on_pre_tool_use(ctx: PreToolContext) -> HookDecision | None:
        if ctx.tool_name not in {"write_file", "edit_file"} or not glossary_path.exists():
            return None
        path = str(ctx.tool_args.get("path") or ctx.tool_args.get("Path") or "")
        if Path(path).suffix.lower() not in DOC_EXTENSIONS:
            return None

        key = "content" if "content" in ctx.tool_args else ("replacement" if "replacement" in ctx.tool_args else "")
        text = str(ctx.tool_args.get(key, "")) if key else ""
        if not text.strip():
            return None

        glossary, _ = parse_glossary(glossary_path)
        index = _load_index(index_path)
        report = check_text(text, glossary, index, domains=domains)
        if report["verdict"] != "BLOCK":
            return None

        if (
            autofix
            and report["summary"]["hard_glossary_violations"] > 0
            and report["summary"]["unexplained_unfamiliar_terms"] < 5
        ):
            fixed, changes = apply_hard_autofix(text, glossary, domains=domains)
            if changes:
                return HookDecision(
                    decision="allow",
                    reason=f"Lexical Guard auto-normalized: {'; '.join(changes)}",
                    overwrite={key: fixed},
                )
        return HookDecision(decision="deny", reason=_format_feedback(report))

    def on_stop(ctx: StopContext) -> StopDecision | None:
        if ctx.continuation_active or not glossary_path.exists():
            return None
        glossary, _ = parse_glossary(glossary_path)
        index = _load_index(index_path)
        report = check_text(ctx.assistant_output, glossary, index, domains=domains)

        if report["text_units"] < MIN_STOP_UNITS and report["summary"]["hard_glossary_violations"] == 0:
            return None

        if report["verdict"] == "BLOCK":
            return StopDecision(decision="continue", reason=_format_feedback(report))

        warns = [u["term"] for u in report["unfamiliar_terms"] if u["severity"] == "warn"]
        if warns:
            return StopDecision(
                decision="stop",
                user_notes=[f"[Lexical Note] Unfamiliar terms not in corpus: {', '.join(warns[:5])}"],
            )
        return None

    bus.on_pre_invocation(on_pre_invocation)
    bus.on_pre_tool_use(on_pre_tool_use)
    bus.on_stop(on_stop)


__all__ = [
    "GlossaryEntry",
    "apply_hard_autofix",
    "build_corpus_index",
    "check_text",
    "format_prompt_glossary",
    "install_lexical_guard_plugin",
    "parse_glossary",
]
