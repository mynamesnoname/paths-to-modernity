"""
Minimal Tool Registry for ToyAgent.

Includes:
  - Core file/shell tools: read_file, write_file, edit_file, run_bash
  - Typed PtM tools (mirroring dsh-plugins/ptm-mode/tools.js):
    ptm_status, ptm_build, ptm_verify
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parent.parent
PTM_PY = REPO_ROOT / "scripts" / "ptm.py"
OUTPUT_CAP = 12000


def _clip(text: str, limit: int = OUTPUT_CAP) -> str:
    if len(text) <= limit:
        return text
    return f"{text[:limit]}\n\n[truncated {len(text) - limit} chars]"


def _resolve_in_workspace(workspace: Path, raw_path: str) -> Path:
    p = Path(raw_path)
    target = (workspace / p).resolve() if not p.is_absolute() else p.resolve()
    ws = workspace.resolve()
    try:
        target.relative_to(ws)
    except ValueError as exc:
        raise ValueError(f"Path escapes workspace boundary: {raw_path}") from exc
    return target


def _run_ptm(workspace: Path, ptm_args: list[str], timeout: int = 30) -> str:
    if not PTM_PY.exists():
        return f"[ptm.py not found at {PTM_PY}]"
    proc = subprocess.run(
        [sys.executable, "-B", str(PTM_PY), *ptm_args, "--workspace", str(workspace)],
        cwd=str(workspace),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    out = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
    return _clip(out.strip() or f"(exit {proc.returncode})")


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[[Path, dict[str, Any]], str]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}
        self._register_defaults()

    def register(self, spec: ToolSpec) -> None:
        self._tools[spec.name] = spec

    def get(self, name: str) -> ToolSpec | None:
        return self._tools.get(name)

    def openai_schemas(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in self._tools.values()
        ]

    def execute(self, workspace: Path, name: str, args: dict[str, Any]) -> str:
        spec = self._tools.get(name)
        if not spec:
            raise KeyError(f"Unknown tool: {name}")
        return spec.handler(workspace, args)

    def _register_defaults(self) -> None:
        def _read_file(ws: Path, args: dict[str, Any]) -> str:
            target = _resolve_in_workspace(ws, str(args["path"]))
            return _clip(target.read_text(encoding="utf-8"))

        def _write_file(ws: Path, args: dict[str, Any]) -> str:
            target = _resolve_in_workspace(ws, str(args["path"]))
            target.parent.mkdir(parents=True, exist_ok=True)
            content = str(args["content"])
            target.write_text(content, encoding="utf-8")
            return f"Wrote {len(content)} chars to {target.relative_to(ws.resolve())}"

        def _edit_file(ws: Path, args: dict[str, Any]) -> str:
            target = _resolve_in_workspace(ws, str(args["path"]))
            raw = target.read_text(encoding="utf-8")
            old = str(args["target"])
            new = str(args["replacement"])
            if old not in raw:
                raise ValueError(f"Target substring not found in {args['path']}")
            updated = raw.replace(old, new)
            target.write_text(updated, encoding="utf-8")
            return f"Updated {target.relative_to(ws.resolve())}"

        def _run_bash(ws: Path, args: dict[str, Any]) -> str:
            cmd = str(args["command"])
            proc = subprocess.run(
                cmd,
                shell=True,
                cwd=str(ws),
                capture_output=True,
                text=True,
                timeout=int(args.get("timeout", 20)),
            )
            out = (proc.stdout or "") + (("\n" + proc.stderr) if proc.stderr else "")
            return _clip(f"[exit {proc.returncode}]\n{out.strip()}")

        self.register(ToolSpec(
            name="read_file",
            description="Read a UTF-8 text file inside the workspace.",
            parameters={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
            handler=_read_file,
        ))
        self.register(ToolSpec(
            name="write_file",
            description="Write or overwrite a UTF-8 text file inside the workspace.",
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
            handler=_write_file,
        ))
        self.register(ToolSpec(
            name="edit_file",
            description="Replace an exact substring in a workspace file.",
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "target": {"type": "string"},
                    "replacement": {"type": "string"},
                },
                "required": ["path", "target", "replacement"],
            },
            handler=_edit_file,
        ))
        self.register(ToolSpec(
            name="run_bash",
            description="Run a shell command inside the workspace.",
            parameters={
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
            handler=_run_bash,
        ))
        self.register(ToolSpec(
            name="ptm_status",
            description="Inspect PtM governance status (graphs, verification freshness, threads).",
            parameters={"type": "object", "properties": {}},
            handler=lambda ws, _args: _run_ptm(ws, ["status"]),
        ))
        self.register(ToolSpec(
            name="ptm_build",
            description="Rebuild generated PtM views, indices, Studio, and AGENTS.md portrait.",
            parameters={"type": "object", "properties": {}},
            handler=lambda ws, _args: _run_ptm(ws, ["build", "--with-portrait"]),
        ))
        self.register(ToolSpec(
            name="ptm_verify",
            description="Run formal verification tests and record SHA-256 freshness receipts.",
            parameters={"type": "object", "properties": {}},
            handler=lambda ws, _args: _run_ptm(ws, ["verify"]),
        ))
