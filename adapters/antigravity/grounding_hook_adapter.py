#!/usr/bin/env python3
"""
Antigravity Lifecycle Hook Adapter for Result Grounding Guard.

Because Antigravity invokes each hook as a stateless subprocess, this adapter
persists a lightweight per-conversation EvidenceLedger in the system temp dir
(`ptm-grounding-<conversationId>.jsonl`) and reuses the single source of truth
in `toy_agent/plugins/result_grounding_guard.py`.

Supported events:
  - PostToolUse : ingest read files / tool outputs into the conversation ledger
  - PreToolUse  : gate `.md`/`.txt` writes on high-confidence numeric copy errors
  - Stop        : loop-safe post-output verification (`continuationActive` guard)
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toy_agent.plugins.result_grounding_guard import (  # noqa: E402
    DOC_EXTENSIONS,
    EvidenceLedger,
    _format_feedback,
    check_grounding,
)


def _ledger_cache_path(conversation_id: str) -> Path:
    safe_id = re.sub(r"[^A-Za-z0-9_.-]+", "_", conversation_id or "default")[:64]
    return Path(tempfile.gettempdir()) / f"ptm-grounding-{safe_id}.jsonl"


def _append_evidence(cache_path: Path, source: str, text: str) -> None:
    if not text.strip():
        return
    record = {"source": source, "text": text[:200_000]}
    with cache_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _load_ledger(cache_path: Path) -> EvidenceLedger:
    ledger = EvidenceLedger()
    if not cache_path.exists():
        return ledger
    try:
        for raw_line in cache_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                rec = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            if isinstance(rec, dict) and isinstance(rec.get("text"), str):
                ledger.ingest_text(rec["text"], source=str(rec.get("source", "tool")))
    except OSError:
        pass
    return ledger


def _extract_last_assistant_text(transcript_path: str) -> str:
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
            if not isinstance(obj, dict):
                continue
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


def _extract_last_tool_output(transcript_path: str) -> str:
    p = Path(transcript_path)
    if not transcript_path or not p.exists():
        return ""
    last_out = ""
    try:
        for raw_line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            if isinstance(obj.get("toolOutput"), str):
                last_out = obj["toolOutput"]
            elif str(obj.get("role", "")).lower() == "tool" and isinstance(obj.get("content"), str):
                last_out = obj["content"]
    except OSError:
        return ""
    return last_out


def _resolve_workspace(payload: dict[str, Any]) -> Path | None:
    ws_paths = payload.get("workspacePaths")
    if isinstance(ws_paths, list) and ws_paths:
        p = Path(str(ws_paths[0]))
        if p.exists():
            return p
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        p = Path(cwd)
        if p.exists():
            return p
    return None


def handle_post_tool_use(payload: dict[str, Any], cache_path: Path) -> dict[str, Any]:
    if payload.get("error"):
        return {}
    tool = payload.get("toolCall") or {}
    name = str(tool.get("name", ""))
    args = tool.get("args") or {}

    # 1. If a file-reading tool ran, ingest the file directly (exact source)
    if name in {"read_file", "view_file"}:
        raw_path = str(args.get("Path") or args.get("AbsolutePath") or args.get("path") or "")
        if raw_path:
            p = Path(raw_path)
            if p.exists() and p.is_file() and p.stat().st_size <= 250_000:
                _append_evidence(cache_path, source=p.name, text=p.read_text(encoding="utf-8", errors="ignore"))
                return {}

    # 2. Otherwise ingest explicit toolOutput or latest tool result from transcript
    direct_out = str(payload.get("toolOutput") or "")
    if not direct_out:
        direct_out = _extract_last_tool_output(str(payload.get("transcriptPath", "")))
    if direct_out.strip():
        _append_evidence(cache_path, source=name or "tool", text=direct_out)
    return {}


def handle_pre_tool_use(payload: dict[str, Any], cache_path: Path) -> dict[str, Any]:
    tool = payload.get("toolCall") or {}
    args = tool.get("args") or {}
    target_path = str(args.get("Path") or args.get("TargetFile") or args.get("path") or "")
    if Path(target_path).suffix.lower() not in DOC_EXTENSIONS:
        return {"decision": "allow"}

    content_key = (
        "Content" if "Content" in args else
        ("Replacement" if "Replacement" in args else
         ("content" if "content" in args else ("replacement" if "replacement" in args else "")))
    )
    text = str(args.get(content_key, "")) if content_key else ""
    if not text.strip():
        return {"decision": "allow"}

    ledger = _load_ledger(cache_path)
    report = check_grounding(text, ledger, workspace=_resolve_workspace(payload))
    if report["verdict"] == "BLOCK":
        return {"decision": "deny", "reason": _format_feedback(report)}
    return {"decision": "allow"}


def handle_stop(payload: dict[str, Any], cache_path: Path) -> dict[str, Any]:
    # Strict infinite-loop guard
    if payload.get("continuationActive"):
        return {}
    if payload.get("terminationReason") not in {None, "", "NO_TOOL_CALL"}:
        return {}

    text = str(payload.get("lastAssistantOutput") or "")
    if not text:
        text = _extract_last_assistant_text(str(payload.get("transcriptPath", "")))
    if not text.strip():
        return {}

    ledger = _load_ledger(cache_path)
    report = check_grounding(text, ledger, workspace=_resolve_workspace(payload))
    if report["verdict"] == "BLOCK":
        return {"decision": "continue", "reason": _format_feedback(report)}
    return {}


def main() -> int:
    raw = sys.stdin.read().strip()
    payload = json.loads(raw) if raw else {}
    event = str(payload.get("hookEventName", ""))
    cache_path = _ledger_cache_path(str(payload.get("conversationId", "default")))

    if event == "PostToolUse":
        out = handle_post_tool_use(payload, cache_path)
    elif event == "PreToolUse":
        out = handle_pre_tool_use(payload, cache_path)
    elif event == "Stop":
        out = handle_stop(payload, cache_path)
    else:
        out = {}

    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
