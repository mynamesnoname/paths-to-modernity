"""Unit and end-to-end tests for Result Grounding Guard."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from toy_agent import LifecycleBus, MockLLM, ToyAgent
from toy_agent.agent import LLMResponse, ToolCall
from toy_agent.plugins.result_grounding_guard import (
    EvidenceLedger,
    check_grounding,
    install_result_grounding_plugin,
)


SAMPLE_BENCHMARK_OUTPUT = """\
Benchmark Summary:
- MuSiQue Recall@10: 86.62% (build_time=2.36s, passages=11,656)
- 2WikiMultiHopQA Recall@10: 97.43% (passages=6,119)
- HotpotQA Recall@10: 99.00% (passages=9,811)
- EnterpriseRAG-Bench: 511,959 docs, build_time=652.79s, unit_cost=0.042
"""


class ResultGroundingGuardTests(unittest.TestCase):
    def test_detects_transposed_digit_copy_error(self) -> None:
        ledger = EvidenceLedger()
        ledger.ingest_text(SAMPLE_BENCHMARK_OUTPUT, source="bench.log")

        # 86.62% miscopied as 86.26% (transposition)
        report = check_grounding("MuSiQue Recall@10 reached 86.26% on 11,656 passages.", ledger)
        self.assertEqual(report["verdict"], "BLOCK")
        self.assertEqual(report["summary"]["hard_issues"], 1)
        issue = report["issues"][0]
        self.assertEqual(issue["kind"], "LIKELY_COPY_ERROR")
        self.assertEqual(issue["claimed"], "86.26%")
        self.assertIn("86.62%", issue["closest_evidence"])

    def test_detects_misattributed_metric(self) -> None:
        ledger = EvidenceLedger()
        ledger.ingest_text(SAMPLE_BENCHMARK_OUTPUT, source="bench.log")

        # 97.43% is real, but belongs to 2WikiMultiHopQA, NOT MuSiQue!
        report = check_grounding("MuSiQue achieved 97.43%.", ledger)
        self.assertEqual(report["verdict"], "BLOCK")
        self.assertEqual(report["issues"][0]["kind"], "MISATTRIBUTED")
        self.assertEqual(report["issues"][0]["claimed"], "97.43%")

    def test_allows_rounding_format_normalization_and_ignores_noise(self) -> None:
        ledger = EvidenceLedger()
        ledger.ingest_text(SAMPLE_BENCHMARK_OUTPUT, source="bench.log")

        # 511959 <-> 511,959; 652.8s rounds 652.79s; 0.8662 <-> 86.62%;
        # list bullets (1., 2.), year (2026), line ref (L54), small int (3) should not trigger noise
        clean_reply = (
            "2026 年测试总结（参考 L54，共 3 项指标）：\n"
            "1. MuSiQue 得分 0.8662（11656 段），耗时 2.4s。\n"
            "2. EnterpriseRAG-Bench 共 511959 篇，建库耗时 652.8s。\n"
        )
        report = check_grounding(clean_reply, ledger)
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["summary"]["hard_issues"], 0)
        self.assertEqual(report["summary"]["soft_issues"], 0)

    def test_soft_warns_on_derived_ungrounded_value(self) -> None:
        ledger = EvidenceLedger()
        ledger.ingest_text(SAMPLE_BENCHMARK_OUTPUT, source="bench.log")

        # 10.88 min is a derived unit conversion of 652.79s (not in text, not edit-dist-1 typo)
        report = check_grounding("EnterpriseRAG-Bench build took about 10.88 min.", ledger)
        self.assertEqual(report["verdict"], "WARN")
        self.assertEqual(report["summary"]["hard_issues"], 0)
        self.assertEqual(report["summary"]["soft_issues"], 1)
        self.assertEqual(report["issues"][0]["kind"], "UNGROUNDED")

    def test_end_to_end_toy_agent_catches_flash_copy_error_and_recovers(self) -> None:
        with tempfile.TemporaryDirectory(prefix="grounding_e2e_") as tmp:
            ws = Path(tmp)
            (ws / "metrics.json").write_text(
                '{"MuSiQue_R10": 86.62, "HotpotQA_R10": 99.00, "docs": 511959}\n',
                encoding="utf-8",
            )

            bus = LifecycleBus()
            install_result_grounding_plugin(bus, gate_doc_writes=True, workspace_fallback=True)

            mock = MockLLM([
                # 1. Model reads metrics.json -> PostToolUse populates EvidenceLedger
                LLMResponse(tool_calls=[
                    ToolCall("r1", "read_file", {"path": "metrics.json"})
                ]),
                # 2. Model tries to write report.md with miscopied 86.26 -> PreToolUse DENY
                LLMResponse(tool_calls=[
                    ToolCall("w1", "write_file", {
                        "path": "report.md",
                        "content": "MuSiQue_R10 = 86.26, docs = 511,959.\n",
                    })
                ]),
                # 3. Model fixes report.md -> PreToolUse ALLOW
                LLMResponse(tool_calls=[
                    ToolCall("w2", "write_file", {
                        "path": "report.md",
                        "content": "MuSiQue_R10 = 86.62, docs = 511,959.\n",
                    })
                ]),
                # 4. Model's chat reply miscopies 99.00 as 99.08 -> Stop triggers single CONTINUE
                LLMResponse(content="总结：MuSiQue_R10 为 86.62，HotpotQA_R10 为 99.08。"),
                # 5. Model corrects reply -> Stop ALLOW
                LLMResponse(content="总结：MuSiQue_R10 为 86.62，HotpotQA_R10 为 99.00。"),
            ])

            agent = ToyAgent(workspace=ws, llm=mock, bus=bus)
            res = agent.run_turn("读取 metrics.json 并写出 report.md")

            self.assertTrue(any("PreToolUse[write_file]: DENY" in e for e in res.events))
            self.assertEqual(sum("Stop: CONTINUE" in e for e in res.events), 1)
            self.assertEqual(res.events[-1], "Stop: ALLOW")
            self.assertIn("86.62", (ws / "report.md").read_text(encoding="utf-8"))
            self.assertIn("99.00", res.final_output)

    def test_antigravity_cli_hook_adapter_subprocess(self) -> None:
        import json
        import subprocess
        import sys
        import uuid

        adapter = (
            Path(__file__).resolve().parent.parent
            / "adapters"
            / "antigravity"
            / "grounding_hook_adapter.py"
        )
        conv_id = f"test-{uuid.uuid4().hex[:8]}"

        def run_hook(payload: dict) -> dict:
            proc = subprocess.run(
                [sys.executable, str(adapter)],
                input=json.dumps(payload, ensure_ascii=False),
                capture_output=True,
                text=True,
                check=True,
            )
            return json.loads(proc.stdout)

        # 1. PostToolUse records benchmark output
        out1 = run_hook({
            "hookEventName": "PostToolUse",
            "conversationId": conv_id,
            "toolCall": {"name": "run_command", "args": {"CommandLine": "python3 eval.py"}},
            "toolOutput": "MuSiQue Recall@10: 86.62%\n2WikiMultiHopQA Recall@10: 97.43%\n",
        })
        self.assertEqual(out1, {})

        # 2. PreToolUse denies .md write with transposed 86.26%
        out2 = run_hook({
            "hookEventName": "PreToolUse",
            "conversationId": conv_id,
            "toolCall": {
                "name": "write_file",
                "args": {"Path": "summary.md", "Content": "MuSiQue Recall@10: 86.26%\n"},
            },
        })
        self.assertEqual(out2["decision"], "deny")
        self.assertIn("86.62%", out2["reason"])

        # 3. Stop triggers single continue on misattributed 97.43% for MuSiQue
        out3 = run_hook({
            "hookEventName": "Stop",
            "conversationId": conv_id,
            "continuationActive": False,
            "terminationReason": "NO_TOOL_CALL",
            "lastAssistantOutput": "MuSiQue Recall@10 达到了 97.43%。",
        })
        self.assertEqual(out3["decision"], "continue")
        self.assertIn("MISATTRIBUTED", out3["reason"])

        # 4. Stop with continuationActive=True allows stop (no infinite loop)
        out4 = run_hook({
            "hookEventName": "Stop",
            "conversationId": conv_id,
            "continuationActive": True,
            "terminationReason": "NO_TOOL_CALL",
            "lastAssistantOutput": "MuSiQue Recall@10 达到了 97.43%。",
        })
        self.assertEqual(out4, {})


if __name__ == "__main__":
    unittest.main()
