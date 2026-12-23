"""End-to-end offline regression tests for ToyAgent, PtM Guard, and Lexical Guard."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from toy_agent import LifecycleBus, MockLLM, ToyAgent
from toy_agent.agent import LLMResponse, ToolCall
from toy_agent.plugins.lexical_guard import (
    build_corpus_index,
    check_text,
    install_lexical_guard_plugin,
    parse_glossary,
)
from toy_agent.plugins.ptm_guard import install_ptm_guard_plugin

REPO_ROOT = Path(__file__).resolve().parent.parent
GLOSSARY_PATH = REPO_ROOT / "glossary.md"


class ToyAgentEndToEndTests(unittest.TestCase):
    def test_ptm_guard_blocks_generated_artifact_and_reminds_dirty_source(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ptm_test_") as tmp:
            ws = Path(tmp)
            (ws / "_aiHumanInteract" / "plan" / "structure").mkdir(parents=True)
            (ws / "_aiHumanInteract" / "state").mkdir(parents=True)
            (ws / "_aiHumanInteract" / "state" / "active.md").write_text(
                "Current focus: WP-001", encoding="utf-8"
            )

            bus = LifecycleBus()
            dirty = install_ptm_guard_plugin(bus)

            mock = MockLLM([
                # 1. Tries to hand-edit generated graph.html -> DENIED
                LLMResponse(tool_calls=[
                    ToolCall("c1", "write_file", {
                        "path": "_aiHumanInteract/plan/structure/graph.html",
                        "content": "bad",
                    })
                ]),
                # 2. Tries bash redirection into generated studio -> DENIED
                LLMResponse(tool_calls=[
                    ToolCall("c2", "run_bash", {
                        "command": "echo oops > _aiHumanInteract/studio/index.html",
                    })
                ]),
                # 3. Edits valid source Markdown node -> ALLOWED & marked dirty
                LLMResponse(tool_calls=[
                    ToolCall("c3", "write_file", {
                        "path": "_aiHumanInteract/plan/WP-001.md",
                        "content": "# WP-001\nUpdated.\n",
                    })
                ]),
                # 4. Stops without ptm_build -> Stop hook steers CONTINUE once
                LLMResponse(content="Done editing WP-001."),
                # 5. After single steer, finishes cleanly (loop guard prevents infinite retry)
                LLMResponse(content="Acknowledged, please run ptm_build next."),
            ])

            agent = ToyAgent(workspace=ws, llm=mock, bus=bus)
            res = agent.run_turn("Update WP-001")

            self.assertTrue(any("PreToolUse[write_file]: DENY" in e for e in res.events))
            self.assertTrue(any("PreToolUse[run_bash]: DENY" in e for e in res.events))
            self.assertTrue(any("Stop: CONTINUE" in e for e in res.events))
            self.assertEqual(res.events[-1], "Stop: ALLOW")
            self.assertFalse((ws / "_aiHumanInteract/plan/structure/graph.html").exists())
            self.assertTrue((ws / "_aiHumanInteract/plan/WP-001.md").exists())
            self.assertIn("_aiHumanInteract/plan/WP-001.md", dirty[agent.session_id])

    def test_lexical_guard_autofix_and_stop_loop_safety(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lex_test_") as tmp:
            ws = Path(tmp)
            corpus_file = ws / "approved_corpus.md"
            corpus_file.write_text(
                "在缔造现代项目中，我们用 halo 和 scatter 描述统计分布，并关注 token 预算。",
                encoding="utf-8",
            )
            index_path = ws / "corpus_index.json"
            build_corpus_index([corpus_file], index_path)

            bus = LifecycleBus()
            install_lexical_guard_plugin(
                bus,
                glossary_path=GLOSSARY_PATH,
                index_path=index_path,
                autofix=True,
            )

            mock = MockLLM([
                # 1. Writes .md with hard avoid terms -> auto-normalized via overwrite
                LLMResponse(tool_calls=[
                    ToolCall("t1", "write_file", {
                        "path": "summary.md",
                        "content": "暗物质晕的散布很大，消耗了不少词元。\n",
                    })
                ]),
                # 2. First reply still violates glossary -> Stop triggers single CONTINUE
                LLMResponse(content="我已整理了暗物质晕的散布分析。"),
                # 3. Second reply fixes it -> Stop allows
                LLMResponse(content="我已整理了 halo 的 scatter 分析。"),
            ])

            agent = ToyAgent(workspace=ws, llm=mock, bus=bus)
            res = agent.run_turn("写一份分析总结")

            written = (ws / "summary.md").read_text(encoding="utf-8")
            self.assertIn("halo", written)
            self.assertIn("scatter", written)
            self.assertIn("token", written)
            self.assertNotIn("暗物质晕", written)
            self.assertEqual(res.final_output, "我已整理了 halo 的 scatter 分析。")
            self.assertEqual(sum("Stop: CONTINUE" in e for e in res.events), 1)

    def test_corpus_unfamiliar_detection_and_glossary_schema(self) -> None:
        glossary, errs = parse_glossary(GLOSSARY_PATH)
        self.assertEqual(errs, [])
        self.assertGreaterEqual(len(glossary), 5)

        with tempfile.TemporaryDirectory(prefix="lex_idx_") as tmp:
            ws = Path(tmp)
            doc = ws / "curated.md"
            doc.write_text("我们在缔造现代中讨论 halo、scatter 与 token。", encoding="utf-8")
            idx = build_corpus_index([doc], ws / "idx.json")

            bad = check_text(
                "构建“超模态认知底座”以降低暗物质晕的散布。",
                glossary,
                idx,
            )
            self.assertEqual(bad["verdict"], "BLOCK")
            self.assertEqual(bad["summary"]["hard_glossary_violations"], 2)
            self.assertGreaterEqual(bad["summary"]["unexplained_unfamiliar_terms"], 1)

            good = check_text("我们继续讨论 halo 与 scatter 的关系。", glossary, idx)
            self.assertEqual(good["verdict"], "PASS")


if __name__ == "__main__":
    unittest.main()
