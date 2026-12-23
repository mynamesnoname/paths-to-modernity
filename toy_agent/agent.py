"""
Minimal Runnable ToyAgent Loop (~200 LOC).

Designed as a clean, zero-dependency reference harness showing how:
  1. Upstream prompt injection (`SessionStart` / `PreInvocation`)
  2. Deterministic tool guards & silent autofix (`PreToolUse` / `PostToolUse`)
  3. Loop-safe post-output verification (`Stop` with `continuation_active`)
work together with PtM governance and Lexical Guard.

Run offline demo:
  python3 -m toy_agent.agent --demo
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from .lifecycle import (
    LifecycleBus,
    PostToolContext,
    PreInvocationContext,
    PreToolContext,
    SessionContext,
    StopContext,
)
from .tools import ToolRegistry


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class LLMResponse:
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


class LLMClient(Protocol):
    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> LLMResponse: ...


class MockLLM:
    """Deterministic scripted LLM for offline demos and regression tests."""

    def __init__(self, responses: list[LLMResponse]) -> None:
        self._responses = list(responses)
        self.calls: list[list[dict[str, Any]]] = []

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> LLMResponse:
        self.calls.append(json.loads(json.dumps(messages, ensure_ascii=False)))
        if not self._responses:
            return LLMResponse(content="(mock exhausted)")
        return self._responses.pop(0)


class OpenAICompatLLM:
    """Zero-dependency OpenAI-compatible /chat/completions client."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        timeout: int = 60,
    ) -> None:
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        self.timeout = timeout
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for OpenAICompatLLM")

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
    ) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "tool_choice": "auto",
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        msg = data["choices"][0]["message"]
        tcs: list[ToolCall] = []
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function") or {}
            raw_args = fn.get("arguments", "{}")
            parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
            tcs.append(ToolCall(id=tc.get("id", str(uuid.uuid4())), name=fn["name"], arguments=parsed_args))
        return LLMResponse(content=msg.get("content") or "", tool_calls=tcs)


@dataclass
class TurnResult:
    final_output: str
    invocations: int
    events: list[str]
    user_notes: list[str]
    messages: list[dict[str, Any]]


class ToyAgent:
    """Minimal agent loop wired to a pluggable LifecycleBus + ToolRegistry."""

    def __init__(
        self,
        workspace: Path,
        llm: LLMClient,
        bus: LifecycleBus | None = None,
        tools: ToolRegistry | None = None,
        system_prompt: str = "You are a disciplined Paths to Modernity (缔造现代) engineering agent.",
        max_invocations: int = 8,
    ) -> None:
        self.workspace = workspace.resolve()
        self.llm = llm
        self.bus = bus or LifecycleBus()
        self.tools = tools or ToolRegistry()
        self.session_id = str(uuid.uuid4())[:8]
        self.max_invocations = max_invocations
        self.messages: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
        self._started = False

    def start_session(self) -> list[str]:
        if self._started:
            return []
        self._started = True
        injected = self.bus.emit_session_start(SessionContext(self.session_id, self.workspace))
        for text in injected:
            self.messages.append({"role": "system", "content": text})
        return injected

    def run_turn(self, user_input: str) -> TurnResult:
        events: list[str] = []
        user_notes: list[str] = []

        if not self._started:
            start_msgs = self.start_session()
            if start_msgs:
                events.append(f"SessionStart: injected {len(start_msgs)} message(s)")

        self.messages.append({"role": "user", "content": user_input})

        continuation_active = False
        invocations = 0
        final_output = ""

        while invocations < self.max_invocations:
            invocations += 1
            pre_msgs = self.bus.emit_pre_invocation(
                PreInvocationContext(
                    session_id=self.session_id,
                    workspace=self.workspace,
                    invocation_num=invocations,
                    user_input=user_input,
                )
            )
            for m in pre_msgs:
                self.messages.append({"role": "system", "content": m})
                events.append(f"PreInvocation[{invocations}]: injected context")

            resp = self.llm.complete(self.messages, self.tools.openai_schemas())

            if resp.tool_calls:
                self.messages.append({
                    "role": "assistant",
                    "content": resp.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.name, "arguments": json.dumps(tc.arguments, ensure_ascii=False)},
                        }
                        for tc in resp.tool_calls
                    ],
                })
                for tc in resp.tool_calls:
                    pre_ctx = PreToolContext(
                        session_id=self.session_id,
                        workspace=self.workspace,
                        tool_name=tc.name,
                        tool_args=dict(tc.arguments),
                    )
                    decision = self.bus.emit_pre_tool_use(pre_ctx)
                    if decision.decision == "deny":
                        events.append(f"PreToolUse[{tc.name}]: DENY ({decision.reason})")
                        self.messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": f"[BLOCKED BY HOOK] {decision.reason}",
                        })
                        continue

                    effective_args = pre_ctx.tool_args
                    notice = f"[HOOK NOTICE: {decision.reason}]\n" if decision.overwrite else ""
                    if decision.overwrite:
                        events.append(f"PreToolUse[{tc.name}]: OVERWRITE ({decision.reason})")
                    else:
                        events.append(f"PreToolUse[{tc.name}]: ALLOW")

                    error: str | None = None
                    try:
                        tool_out = self.tools.execute(self.workspace, tc.name, effective_args)
                    except Exception as exc:  # noqa: BLE001
                        error = str(exc)
                        tool_out = f"[TOOL ERROR] {error}"

                    self.bus.emit_post_tool_use(
                        PostToolContext(
                            session_id=self.session_id,
                            workspace=self.workspace,
                            tool_name=tc.name,
                            tool_args=effective_args,
                            result=tool_out,
                            error=error,
                        )
                    )
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": f"{notice}{tool_out}",
                    })
                continue

            # Model produced a final assistant message (no tool calls)
            final_output = resp.content
            self.messages.append({"role": "assistant", "content": final_output})

            stop_dec = self.bus.emit_stop(
                StopContext(
                    session_id=self.session_id,
                    workspace=self.workspace,
                    user_input=user_input,
                    assistant_output=final_output,
                    continuation_active=continuation_active,
                )
            )
            user_notes.extend(stop_dec.user_notes)

            if stop_dec.decision == "continue":
                continuation_active = True
                events.append(f"Stop: CONTINUE ({stop_dec.reason})")
                self.messages.append({"role": "system", "content": stop_dec.reason})
                continue

            events.append("Stop: ALLOW")
            break

        return TurnResult(
            final_output=final_output,
            invocations=invocations,
            events=events,
            user_notes=user_notes,
            messages=self.messages,
        )


def _run_offline_demo() -> int:
    """Self-contained demo showcasing PtM Guard + Lexical Guard in action."""
    import tempfile

    from .plugins.lexical_guard import install_lexical_guard_plugin
    from .plugins.ptm_guard import install_ptm_guard_plugin

    repo_root = Path(__file__).resolve().parent.parent
    glossary = repo_root / "glossary.md"
    index = repo_root / "experiments" / "lexical-guard" / "corpus_index.json"

    with tempfile.TemporaryDirectory(prefix="ptm_toy_demo_") as tmp:
        ws = Path(tmp)
        (ws / "_aiHumanInteract" / "plan" / "structure").mkdir(parents=True)

        bus = LifecycleBus()
        install_ptm_guard_plugin(bus)
        install_lexical_guard_plugin(bus, glossary_path=glossary, index_path=index if index.exists() else None, autofix=True)

        # Scripted mock LLM that:
        # 1) tries to overwrite a generated PtM file -> DENIED by ptm_guard
        # 2) writes a Markdown note with "暗物质晕"/"散布" -> AUTO-FIXED by lexical_guard
        # 3) outputs a reply with "词元" -> STEERED ONCE by Stop hook -> revises to "token"
        mock = MockLLM([
            LLMResponse(tool_calls=[
                ToolCall("tc_1", "write_file", {
                    "path": "_aiHumanInteract/plan/structure/graph.html",
                    "content": "<h1>hand edit</h1>",
                })
            ]),
            LLMResponse(tool_calls=[
                ToolCall("tc_2", "write_file", {
                    "path": "notes/halo_summary.md",
                    "content": "暗物质晕的质量分布呈现出明显散布特征。\n",
                })
            ]),
            LLMResponse(content="总结已完成：我们在分析暗物质晕时控制了词元消耗，并写入了 notes/halo_summary.md。"),
            LLMResponse(content="总结已完成：我们在分析 halo 时控制了 token 消耗，并写入了 notes/halo_summary.md。"),
        ])

        agent = ToyAgent(workspace=ws, llm=mock, bus=bus)
        res = agent.run_turn("整理一份 halo 分析笔记并保存。")

        print("=== ToyAgent Offline Demo Trace ===")
        for ev in res.events:
            print(" •", ev)
        print("\n=== Written File (after PreToolUse autofix) ===")
        print((ws / "notes" / "halo_summary.md").read_text(encoding="utf-8").strip())
        print("\n=== Final Assistant Output (after Stop guard) ===")
        print(res.final_output)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Paths to Modernity ToyAgent CLI")
    parser.add_argument("--demo", action="store_true", help="Run zero-cost offline demo with MockLLM")
    parser.add_argument("--workspace", default=".", help="Target workspace directory")
    parser.add_argument("--prompt", help="Single prompt to run via OpenAI-compatible API")
    args = parser.parse_args()

    if args.demo:
        return _run_offline_demo()

    if args.prompt:
        from .plugins.lexical_guard import install_lexical_guard_plugin
        from .plugins.ptm_guard import install_ptm_guard_plugin

        repo_root = Path(__file__).resolve().parent.parent
        bus = LifecycleBus()
        install_ptm_guard_plugin(bus)
        glossary = repo_root / "glossary.md"
        if glossary.exists():
            install_lexical_guard_plugin(bus, glossary_path=glossary, autofix=True)
        agent = ToyAgent(workspace=Path(args.workspace), llm=OpenAICompatLLM(), bus=bus)
        res = agent.run_turn(args.prompt)
        print(res.final_output)
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
