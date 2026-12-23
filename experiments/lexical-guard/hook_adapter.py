#!/usr/bin/env python3
"""
Antigravity Lifecycle Hook Adapter for Lexical Guard.

Reads Antigravity hook JSON payload from stdin and writes contract-compliant
JSON to stdout for:
  - PreInvocation : inject compact glossary constraints on first invocation
  - PreToolUse    : gate (or autofix) write_file / edit_file on Markdown/text docs
  - Stop          : loop-safe post-turn gate for long responses with hard violations
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from lexical_guard import (
    apply_hard_autofix,
    check_text,
    format_prompt_glossary,
    parse_glossary,
)

DOC_EXTENSIONS = {".md", ".markdown", ".txt", ".mdx"}
MIN_STOP_CHECK_UNITS = 120


def _load_index(index_path: Path | None) -> dict[str, Any] | None:
    if index_path and index_path.exists():
        try:
            return json.loads(index_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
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
            "Prefer plain phrasing, or add a brief parenthetical gloss if the new concept is genuinely needed."
        )
    return "\n".join(lines)


def _extract_last_assistant_text(transcript_path: str) -> str:
    """Best-effort extraction of the latest assistant text from a JSONL transcript."""
    p = Path(transcript_path)
    if not transcript_path or not p.exists():
        return ""
    last_text = ""
    try:
        for raw_line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            # Support common transcript shapes (role/content or plannerResponse/response)
            if isinstance(obj, dict):
                role = str(obj.get("role", "")).lower()
                if role in {"assistant", "model"} and isinstance(obj.get("content"), str):
                    last_text = obj["content"]
                elif isinstance(obj.get("response"), str):
                    last_text = obj["response"]
                elif isinstance(obj.get("text"), str) and obj.get("type") in {"response", "assistant"}:
                    last_text = obj["text"]
    except OSError:
        return ""
    return last_text


def handle_pre_invocation(payload: dict[str, Any], glossary_path: Path) -> dict[str, Any]:
    # Inject only on the first invocation of a user turn to avoid repeating in trajectory
    if payload.get("invocationNum", 1) != 1:
        return {}
    glossary, _ = parse_glossary(glossary_path)
    snippet = format_prompt_glossary(glossary)
    if not snippet:
        return {}
    return {
        "injectSteps": [
            {"systemMessage": {"systemMessage": snippet}}
        ]
    }


def handle_pre_tool_use(
    payload: dict[str, Any],
    glossary_path: Path,
    index_path: Path | None,
    autofix: bool = False,
) -> dict[str, Any]:
    tool = payload.get("toolCall") or {}
    tool_name = str(tool.get("name", ""))
    args = tool.get("args") or {}

    target_path = str(args.get("Path") or args.get("TargetFile") or "")
    if Path(target_path).suffix.lower() not in DOC_EXTENSIONS:
        return {"decision": "allow"}

    content_key = "Content" if "Content" in args else ("Replacement" if "Replacement" in args else "")
    text = str(args.get(content_key, "")) if content_key else ""
    if not text.strip():
        return {"decision": "allow"}

    glossary, _ = parse_glossary(glossary_path)
    index = _load_index(index_path)
    report = check_text(text, glossary, index)

    if report["verdict"] != "BLOCK":
        return {"decision": "allow"}

    # Optional deterministic autofix for hard glossary violations when no severe jargon block
    if autofix and report["summary"]["hard_glossary_violations"] > 0 and report["summary"]["unexplained_unfamiliar_terms"] < 5:
        fixed, changes = apply_hard_autofix(text, glossary)
        if changes:
            return {
                "decision": "allow",
                "reason": f"Lexical Guard auto-normalized: {'; '.join(changes)}",
                "overwrite": {content_key: fixed},
            }

    return {
        "decision": "deny",
        "reason": _format_feedback(report),
    }


def handle_stop(
    payload: dict[str, Any],
    glossary_path: Path,
    index_path: Path | None,
) -> dict[str, Any]:
    # Strict infinite-loop guard: never block twice on the same turn
    if payload.get("continuationActive"):
        return {}
    if payload.get("terminationReason") not in {None, "", "NO_TOOL_CALL"}:
        return {}

    text = str(payload.get("lastAssistantOutput") or "")
    if not text:
        text = _extract_last_assistant_text(str(payload.get("transcriptPath", "")))
    if not text.strip():
        return {}

    glossary, _ = parse_glossary(glossary_path)
    index = _load_index(index_path)
    report = check_text(text, glossary, index)

    # Skip short conversational replies unless there is a hard glossary violation
    if report["text_units"] < MIN_STOP_CHECK_UNITS and report["summary"]["hard_glossary_violations"] == 0:
        return {}

    if report["verdict"] == "BLOCK":
        return {
            "decision": "continue",
            "reason": _format_feedback(report),
        }
    return {}


def main() -> int:
    parser = argparse.ArgumentParser(description="Lexical Guard Hook Adapter")
    parser.add_argument("--glossary", required=True)
    parser.add_argument("--index", default="")
    parser.add_argument("--autofix", action="store_true", help="Auto-patch hard glossary terms in PreToolUse")
    args = parser.parse_args()

    raw = sys.stdin.read().strip()
    payload = json.loads(raw) if raw else {}
    event = str(payload.get("hookEventName", ""))

    glossary_path = Path(args.glossary)
    index_path = Path(args.index) if args.index else None

    if event == "PreInvocation":
        out = handle_pre_invocation(payload, glossary_path)
    elif event == "PreToolUse":
        out = handle_pre_tool_use(payload, glossary_path, index_path, autofix=args.autofix)
    elif event == "Stop":
        out = handle_stop(payload, glossary_path, index_path)
    else:
        out = {}

    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
