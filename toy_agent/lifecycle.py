"""
Unified Harness Lifecycle Bus.

Defines the minimal 5-event contract that maps cleanly across harnesses:
  - Antigravity : SessionStart / PreInvocation / PreToolUse / PostToolUse / Stop
  - DSH (Cordis): preset:policy / tools.guard / tools/result / session/event / agent/turn-stopping
  - Claude Code : SessionStart / UserPromptSubmit / PreToolUse / PostToolUse / Stop
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


@dataclass
class SessionContext:
    session_id: str
    workspace: Path


@dataclass
class PreInvocationContext:
    session_id: str
    workspace: Path
    invocation_num: int
    user_input: str


@dataclass
class PreToolContext:
    session_id: str
    workspace: Path
    tool_name: str
    tool_args: dict[str, Any]


@dataclass
class PostToolContext:
    session_id: str
    workspace: Path
    tool_name: str
    tool_args: dict[str, Any]
    result: str
    error: str | None = None


@dataclass
class StopContext:
    session_id: str
    workspace: Path
    user_input: str
    assistant_output: str
    continuation_active: bool = False


@dataclass
class HookDecision:
    decision: str = "allow"  # "allow" | "deny"
    reason: str = ""
    overwrite: dict[str, Any] | None = None


@dataclass
class StopDecision:
    decision: str = "stop"  # "stop" | "continue"
    reason: str = ""
    user_notes: list[str] = field(default_factory=list)


class LifecycleBus:
    """In-process lifecycle hook dispatcher for ToyAgent plugins."""

    def __init__(self) -> None:
        self._session_start: list[Callable[[SessionContext], list[str]]] = []
        self._pre_invocation: list[Callable[[PreInvocationContext], list[str]]] = []
        self._pre_tool: list[Callable[[PreToolContext], HookDecision | None]] = []
        self._post_tool: list[Callable[[PostToolContext], None]] = []
        self._stop: list[Callable[[StopContext], StopDecision | None]] = []

    def on_session_start(self, fn: Callable[[SessionContext], list[str]]) -> None:
        self._session_start.append(fn)

    def on_pre_invocation(self, fn: Callable[[PreInvocationContext], list[str]]) -> None:
        self._pre_invocation.append(fn)

    def on_pre_tool_use(self, fn: Callable[[PreToolContext], HookDecision | None]) -> None:
        self._pre_tool.append(fn)

    def on_post_tool_use(self, fn: Callable[[PostToolContext], None]) -> None:
        self._post_tool.append(fn)

    def on_stop(self, fn: Callable[[StopContext], StopDecision | None]) -> None:
        self._stop.append(fn)

    def emit_session_start(self, ctx: SessionContext) -> list[str]:
        injected: list[str] = []
        for fn in self._session_start:
            msgs = fn(ctx)
            if msgs:
                injected.extend(msgs)
        return injected

    def emit_pre_invocation(self, ctx: PreInvocationContext) -> list[str]:
        injected: list[str] = []
        for fn in self._pre_invocation:
            msgs = fn(ctx)
            if msgs:
                injected.extend(msgs)
        return injected

    def emit_pre_tool_use(self, ctx: PreToolContext) -> HookDecision:
        """Run guards sequentially; stop immediately on deny, merge overwrites."""
        reasons: list[str] = []
        merged_overwrite: dict[str, Any] = {}
        for fn in self._pre_tool:
            res = fn(ctx)
            if res is None:
                continue
            if res.decision == "deny":
                return res
            if res.overwrite:
                ctx.tool_args = {**ctx.tool_args, **res.overwrite}
                merged_overwrite.update(res.overwrite)
            if res.reason:
                reasons.append(res.reason)
        return HookDecision(
            decision="allow",
            reason="; ".join(reasons),
            overwrite=merged_overwrite or None,
        )

    def emit_post_tool_use(self, ctx: PostToolContext) -> None:
        for fn in self._post_tool:
            fn(ctx)

    def emit_stop(self, ctx: StopContext) -> StopDecision:
        """Collect stop decisions; any `continue` steers another turn (unless already continued)."""
        continue_reasons: list[str] = []
        notes: list[str] = []
        for fn in self._stop:
            res = fn(ctx)
            if res is None:
                continue
            if res.user_notes:
                notes.extend(res.user_notes)
            if res.decision == "continue" and not ctx.continuation_active:
                continue_reasons.append(res.reason or "Hook requested continuation.")
        if continue_reasons:
            return StopDecision(
                decision="continue",
                reason="\n".join(continue_reasons),
                user_notes=notes,
            )
        return StopDecision(decision="stop", user_notes=notes)
