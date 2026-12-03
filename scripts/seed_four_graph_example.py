#!/usr/bin/env python3
"""Seed the canonical Four-Graph Worked Example (`assets/four-graph-example/`)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
from ptm_core import SYNTHESIS_SCHEMA, format_front_matter, run_formal_verification  # noqa: E402
from ptm_memory import EpisodicMemoryStore  # noqa: E402


SVG_DIRECT_CANVAS = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 146">
  <rect width="380" height="146" rx="8" fill="#F6F6F4" stroke="#CFD6DE"/>
  <text x="14" y="21" font-family="sans-serif" font-size="10.5" font-weight="700" fill="#1F5A52">Epistemic Prototype A · 直接画布操作 + 侧栏非阻塞三态声明 (Selected)</text>
  <rect x="14" y="30" width="236" height="82" rx="6" fill="#FFFFFF" stroke="#9CCFC7" stroke-width="1.4"/>
  <polyline points="24,96 56,88 84,54 114,90 148,68 184,42 212,90 238,85" fill="none" stroke="#3B7A8C" stroke-width="2"/>
  <circle cx="84" cy="54" r="4.5" fill="#1F5A52"/>
  <circle cx="184" cy="42" r="4.5" fill="#6E5DC6"/>
  <rect x="34" y="35" width="98" height="14" rx="3" fill="#EAF7F5"/>
  <text x="39" y="45" font-family="monospace" font-size="8.8" font-weight="600" fill="#1F5A52">Peak-412nm [Active]</text>
  <rect x="258" y="30" width="108" height="82" rx="6" fill="#FDF6E7" stroke="#E2C285"/>
  <text x="266" y="47" font-family="sans-serif" font-size="9.5" font-weight="700" fill="#7A5213">三态技术声明</text>
  <rect x="266" y="55" width="92" height="15" rx="3" fill="#EDF7F0"/><text x="271" y="66" font-family="sans-serif" font-size="8.5" fill="#234B36">✓ 理解且同意</text>
  <rect x="266" y="74" width="92" height="15" rx="3" fill="#FFF4DC" stroke="#D9A648"/><text x="271" y="85" font-family="sans-serif" font-size="8.5" fill="#7A5213">★ 暂存KD先做原型</text>
  <rect x="266" y="93" width="92" height="14" rx="3" fill="#FCEEEE"/><text x="271" y="103" font-family="sans-serif" font-size="8.5" fill="#873535">✕ 否决并提方案</text>
  <text x="14" y="131" font-family="sans-serif" font-size="10" fill="#52606D">物理旋转结论：视线不离开光谱曲线，未理解技术一键挂入 KD 书签不打断心流。</text>
</svg>
"""

SVG_MODAL_QUEUE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 146">
  <rect width="380" height="146" rx="8" fill="#F6F6F4" stroke="#CFD6DE"/>
  <text x="14" y="21" font-family="sans-serif" font-size="11" font-weight="700" fill="#873F3F">Epistemic Prototype B · 传统阻塞弹窗逐条审批 (Rejected after seeing)</text>
  <rect x="14" y="30" width="352" height="82" rx="6" fill="#E6E9EC"/>
  <rect x="74" y="38" width="232" height="66" rx="6" fill="#FFFFFF" stroke="#E0ACAC" stroke-width="1.5"/>
  <text x="88" y="56" font-family="sans-serif" font-size="10" font-weight="700" fill="#873F3F">Confirm Technical Step (4 of 11)?</text>
  <text x="88" y="72" font-family="sans-serif" font-size="9" fill="#616E7C">Use CQRS Event-Sourced Snapshot Store? (Recommended)</text>
  <rect x="88" y="81" width="66" height="16" rx="4" fill="#31577D"/><text x="103" y="92" font-family="sans-serif" font-size="9" fill="#FFF">Agree</text>
  <text x="14" y="131" font-family="sans-serif" font-size="10" fill="#873F3F">问题暴露：遮挡工作区并诱导机械点击 Agree（伪审查）。</text>
</svg>
"""


def seed_example(target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)

    # 1. Adopt protocol + Install Plan Graph v4 bundle cleanly
    subprocess.run(
        [sys.executable, "-B", str(SKILL_ROOT / "scripts" / "adopt_project.py"), str(target)],
        check=True,
    )
    subprocess.run(
        [sys.executable, "-B", str(SKILL_ROOT / "scripts" / "install_plan_graph.py"), str(target), "--update-agents"],
        check=True,
    )

    # 2. Seed realistic source code for Scripts Graph AST extraction
    (target / "src").mkdir(exist_ok=True)
    (target / "web").mkdir(exist_ok=True)
    (target / "tests").mkdir(exist_ok=True)

    (target / "src" / "spectral_store.py").write_text(
        '"""Persistent addressable store for spectral peak features and annotations."""\n\n'
        "from __future__ import annotations\n\n"
        "class SpectralFeatureStore:\n"
        "    def __init__(self) -> None:\n"
        "        self._features: dict[str, dict] = {}\n\n"
        "    def upsert_peak(self, feature_id: str, wavelength_nm: float, note: str = '') -> dict:\n"
        "        rec = {'id': feature_id, 'wavelength_nm': wavelength_nm, 'note': note}\n"
        "        self._features[feature_id] = rec\n"
        "        return rec\n\n"
        "    def get_peak(self, feature_id: str) -> dict | None:\n"
        "        return self._features.get(feature_id)\n",
        encoding="utf-8",
    )

    (target / "src" / "triage_gate.py").write_text(
        '"""Three-way technical disclosure gate and reversible prototype scope checker."""\n\n'
        "from __future__ import annotations\n\n"
        "ALLOWED_TRIAGE = {'understood_agreed', 'not_understood_prototype', 'disagreed_counterproposal'}\n\n"
        "def classify_disclosure(term: str, choice: str) -> dict:\n"
        "    if choice not in ALLOWED_TRIAGE:\n"
        "        raise ValueError(f'Invalid choice: {choice}')\n"
        "    return {'term': term, 'choice': choice, 'bookmark': choice == 'not_understood_prototype'}\n",
        encoding="utf-8",
    )

    (target / "src" / "workbench_api.py").write_text(
        '"""Main workbench entrypoint coordinating spectral features and non-blocking triage."""\n\n'
        "from __future__ import annotations\n"
        "from src.spectral_store import SpectralFeatureStore\n"
        "from src.triage_gate import classify_disclosure\n\n"
        "class WorkbenchSession:\n"
        "    def __init__(self) -> None:\n"
        "        self.store = SpectralFeatureStore()\n\n"
        "    def inspect_and_tag(self, fid: str, nm: float, tech_choice: str) -> dict:\n"
        "        peak = self.store.upsert_peak(fid, nm)\n"
        "        gate = classify_disclosure('Hebbian Associative Index', tech_choice)\n"
        "        return {'peak': peak, 'triage': gate}\n\n"
        "def main() -> None:\n"
        "    session = WorkbenchSession()\n"
        "    session.inspect_and_tag('PK-412', 412.5, 'not_understood_prototype')\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )

    (target / "web" / "SpectralCanvas.ts").write_text(
        "// Direct-manipulation spectral feature canvas without modal interruptions\n"
        "export interface PeakHandle { id: string; wavelengthNm: number; selected: boolean; }\n"
        "export function selectPeakDirectly(handles: PeakHandle[], id: string): PeakHandle[] {\n"
        "  return handles.map(h => ({ ...h, selected: h.id === id }));\n"
        "}\n",
        encoding="utf-8",
    )

    (target / "tests" / "test_workbench.py").write_text(
        '"""Verify spectral workbench session and 3-way technical triage."""\n\n'
        "import unittest\n"
        "from src.workbench_api import WorkbenchSession\n\n"
        "class WorkbenchTests(unittest.TestCase):\n"
        "    def test_provisional_bookmark_flow(self) -> None:\n"
        "        ws = WorkbenchSession()\n"
        "        out = ws.inspect_and_tag('PK-001', 532.0, 'not_understood_prototype')\n"
        "        self.assertTrue(out['triage']['bookmark'])\n",
        encoding="utf-8",
    )

    # 3. Seed Utterance & Epistemic Prototypes + Intent Graph
    int_root = target / "_aiHumanInteract" / "intent"
    (int_root / "utterances").mkdir(parents=True, exist_ok=True)
    (int_root / "prototypes").mkdir(parents=True, exist_ok=True)
    (int_root / "nodes").mkdir(parents=True, exist_ok=True)

    (int_root / "utterances" / "UTT-001.md").write_text(
        "# UTT-001 · 初始对话原话记录\n\n"
        "> 用户（2026-11-24）：“我想让这个科学光谱 Agent 更快，像在实验台上直接拨动旋钮看谱线一样顺手；"
        "另外遇到我不懂的底层算法别让我一直盲目点 Agree，先记下来把原型跑通，等我看到效果再决定留不留。”\n",
        encoding="utf-8",
    )
    (int_root / "prototypes" / "direct-canvas.svg").write_text(SVG_DIRECT_CANVAS, encoding="utf-8")
    (int_root / "prototypes" / "modal-queue.svg").write_text(SVG_MODAL_QUEUE, encoding="utf-8")

    intents = [
        (
            {
                "id": "INT-001",
                "title": "让科学光谱 Agent 交互更快且具备直接操作感",
                "status": "crystallized",
                "updated": "2026-11-24",
                "raw_utterance": "我想让这个科学光谱 Agent 更快，像在实验台上直接拨动旋钮看谱线一样顺手。",
                "utterance_ref": "_aiHumanInteract/intent/utterances/UTT-001.md",
                "parent": None,
                "depends_on": [],
                "enables": [],
                "validates": [],
                "supersedes": [],
                "conflicts_with": [],
                "refines": [],
                "branches_from": [],
                "constrains": [],
                "concepts": [
                    {
                        "name": "科学光谱 Agent",
                        "role": "subject",
                        "status": "anchored",
                        "definition": "面向科研人员的光谱特征识别、标注与跨会话对比工作台",
                    },
                    {
                        "name": "更快",
                        "role": "outcome",
                        "status": "resolved",
                        "selected_variant": "IV-3",
                        "interpretive_variants": [
                            {"id": "IV-1", "meaning": "降低单次推理端到端毫秒级延迟"},
                            {"id": "IV-2", "meaning": "扩大后台批量光谱算力吞吐"},
                            {"id": "IV-3", "meaning": "消除低信息量的人工审批弹窗，缩短从想法到可见反馈的认知回路"},
                            {"id": "IV-4", "meaning": "纯底层数值计算代码加速"},
                        ],
                    },
                ],
                "implementation_alternatives": [
                    {
                        "id": "IA-1",
                        "approach": "直接画布选中谱峰 + 侧栏非阻塞三态技术声明条",
                        "selected": True,
                        "prototype": "_aiHumanInteract/intent/prototypes/direct-canvas.svg",
                    },
                    {
                        "id": "IA-2",
                        "approach": "传统分步模态弹窗逐项点击 Agree 审批",
                        "selected": False,
                        "prototype": "_aiHumanInteract/intent/prototypes/modal-queue.svg",
                    },
                ],
                "plan_refs": ["LT-001", "WP-001"],
                "knowledge_debt_refs": ["KD-003"],
                "spec_refs": ["SPEC-001", "SPEC-003"],
                "qualities": [
                    "操作科学对象应像拨动实体仪器一样直接连贯，不退化为管理弹窗",
                ],
            },
            "# INT-001 · 让科学光谱 Agent 交互更快且具备直接操作感\n\n"
            "## Raw Utterance\n\n用户原始诉求聚焦在“更快”与“像拨动旋钮一样顺手”。\n\n"
            "## Concept Decomposition\n\n经向决策者展示四个解释性变体（IV-1..IV-4），确认“更快”的核心瓶颈并非 GPU 推理耗时，而是每一步技术确认造成的思维打断（选择 IV-3）。\n\n"
            "## Epistemic Probes & Alternatives\n\n制作两份 SVG 认知原型对比（Physical Rotation），用户一眼否决模态审批流（IA-2），选定直接画布 + 侧边书签流（IA-1）。\n\n"
            "## Pragmatic Handoff\n\n映射至长期规划 `LT-001` 与工作包 `WP-001`。",
        ),
        (
            {
                "id": "INT-002",
                "title": "对未理解技术采用三态分拣与可回溯知识债书签",
                "status": "clarified",
                "updated": "2026-11-24",
                "raw_utterance": "遇到我不懂的底层算法别让我一直盲目点 Agree，先记下来把原型跑通，等我看到效果再决定留不留。",
                "utterance_ref": "_aiHumanInteract/intent/utterances/UTT-001.md",
                "parent": "INT-001",
                "depends_on": [],
                "enables": ["INT-003"],
                "validates": [],
                "supersedes": ["INT-004"],
                "conflicts_with": [],
                "refines": ["INT-001"],
                "branches_from": [],
                "constrains": [],
                "concepts": [
                    {
                        "name": "非完全技术能力责任人",
                        "role": "authority",
                        "status": "resolved",
                        "definition": "拥有目标与体验最终裁决权及技术知情权，但无需在原型前独立精通每项底层机制",
                    },
                    {
                        "name": "先记下来跑通原型",
                        "role": "mechanism",
                        "status": "resolved",
                        "selected_variant": "IV-1",
                        "interpretive_variants": [
                            {"id": "IV-1", "meaning": "创建带重审触发条件与图谱回链的 Knowledge Debt 书签，以后可肯定或否决重组"},
                            {"id": "IV-2", "meaning": "生成待学习的课后技术教程清单"},
                        ],
                    },
                ],
                "implementation_alternatives": [
                    {
                        "id": "IA-1",
                        "approach": "三态质询选择（理解同意 / 暂不理解先做原型记入KD / 不同意并提新观点）",
                        "selected": True,
                    }
                ],
                "plan_refs": ["MT-001", "WP-002", "WP-003"],
                "knowledge_debt_refs": ["KD-001"],
                "spec_refs": ["SPEC-001", "SPEC-004"],
                "qualities": ["诚实记录未知，绝不把沉默或顺从伪装成技术背书"],
            },
            "# INT-002 · 三态技术分拣与知识债书签\n\n## Concept Decomposition\n\n拒绝把知识债变成学习作业（排除 IV-2），确立可随时反悔并驱动图重组的书签模型（IV-1），并替代早期全黑盒隐藏设想 `INT-004`。",
        ),
        (
            {
                "id": "INT-003",
                "title": "跨会话保持谱峰特征可寻址与历史审计",
                "status": "exploring",
                "updated": "2026-11-24",
                "raw_utterance": "下周回来继续看同一组光谱时，不管是键盘快捷键还是 Agent 都要能直接指到同一个谱峰特征。",
                "utterance_ref": None,
                "parent": "INT-001",
                "depends_on": [],
                "enables": [],
                "validates": [],
                "supersedes": [],
                "conflicts_with": ["INT-004"],
                "refines": ["INT-001"],
                "branches_from": ["INT-002"],
                "constrains": ["INT-002"],
                "concepts": [
                    {
                        "name": "同一谱峰可寻址身份",
                        "role": "invariant",
                        "status": "resolved",
                        "definition": "跨会话稳定的 `PK-###` 标识，供 UI 画布与 Agent 对话共同引用",
                    },
                    {
                        "name": "历史状态回放粒度",
                        "role": "constraint",
                        "status": "ambiguous",
                        "selected_variant": "IV-1",
                        "interpretive_variants": [
                            {"id": "IV-1", "meaning": "仅需保存当前最新标注与决策快照"},
                            {"id": "IV-2", "meaning": "需要任意时刻逐事件严格重放（Event Sourcing）"},
                        ],
                    },
                ],
                "implementation_alternatives": [],
                "plan_refs": ["MT-002", "WP-004", "WP-005"],
                "knowledge_debt_refs": ["KD-002"],
                "spec_refs": ["SPEC-002"],
                "qualities": ["恢复上下文轻快透明，不引入笨重的运维负担"],
            },
            "# INT-003 · 跨会话谱峰可寻址与历史审计\n\n## Concept Decomposition\n\n原型阶段先采用轻量快照存储，将 Event Sourcing 记入 `KD-002` 待真实多版本冲突出现时重审。",
        ),
        (
            {
                "id": "INT-004",
                "title": "备选意图：对用户完全隐藏底层算法与数据策略",
                "status": "superseded",
                "updated": "2026-11-24",
                "raw_utterance": "干脆什么技术词都别给我看，全让 Agent 自己黑盒做主行不行？",
                "utterance_ref": None,
                "parent": "INT-001",
                "depends_on": [],
                "enables": [],
                "validates": [],
                "supersedes": [],
                "conflicts_with": ["INT-003"],
                "alternative_of": "INT-002",
                "refines": [],
                "branches_from": [],
                "constrains": [],
                "concepts": [
                    {
                        "name": "全黑盒免打扰代理",
                        "role": "mechanism",
                        "status": "resolved",
                        "definition": "跳过所有技术架构声明，由 Agent 单方面决定存储与检索策略",
                    }
                ],
                "implementation_alternatives": [],
                "plan_refs": ["WP-003"],
                "knowledge_debt_refs": [],
                "qualities": ["短期零操作成本，但丧失后续审计与推翻锚点"],
            },
            "# INT-004 · 备选意图：完全隐藏底层技术策略\n\n## Resolution\n\n经对比被 `INT-002` 替代（`superseded`），因其与 `INT-003` 的跨会话可审计要求正面冲突。",
        ),
        (
            {
                "id": "INT-005",
                "title": "实证检验直接画布与书签流是否消除伪同意摩擦",
                "status": "clarified",
                "updated": "2026-11-24",
                "raw_utterance": "做完第一版后我们要跑一遍真实标注回放，确认真的不用点弹窗也不会漏掉关键技术债。",
                "utterance_ref": None,
                "parent": "INT-001",
                "depends_on": ["INT-002"],
                "enables": [],
                "validates": ["INT-001", "INT-002"],
                "supersedes": [],
                "conflicts_with": [],
                "refines": [],
                "branches_from": [],
                "constrains": [],
                "concepts": [
                    {
                        "name": "零弹窗回放验收",
                        "role": "validation",
                        "status": "resolved",
                        "definition": "通过端到端会话测试验证谱峰直选与 KD 书签挂起闭环",
                    }
                ],
                "implementation_alternatives": [],
                "plan_refs": ["WP-006"],
                "knowledge_debt_refs": [],
                "qualities": ["用可运行原型和回归用例说话"],
            },
            "# INT-005 · 实证检验直接画布与书签流\n\n## Validation Scope\n\n依赖 `INT-002` 的三态分拣机制就位，并反向验证 `INT-001` 与 `INT-002` 的核心体验假设。",
        ),
    ]
    for meta, body in intents:
        (int_root / "nodes" / f"{meta['id']}.md").write_text(
            format_front_matter(meta, body), encoding="utf-8"
        )

    # 3B. Seed Spec Graph (4 Pillars: Invariant, Glossary, Standard, Contract + Superseded Alt)
    spec_root = target / "_aiHumanInteract" / "specs" / "nodes"
    spec_root.mkdir(parents=True, exist_ok=True)
    specs = [
        (
            {
                "id": "SPEC-001",
                "title": "核心光谱画布零模态阻塞与显式授权铁律",
                "kind": "invariant",
                "status": "enforced",
                "enforcement": "must_not",
                "updated": "2026-11-24",
                "summary": "光谱分析主画布严禁弹出阻断式技术确认弹窗，且沉默或超时绝不视同技术授权。",
                "parent": None,
                "depends_on": [],
                "enables": [],
                "validates": [],
                "supersedes": [],
                "conflicts_with": [],
                "canonical_term": None,
                "forbidden_aliases": [],
                "do_rules": [
                    "所有底层技术声明必须以非阻塞侧栏或内联条呈现",
                    "谱峰选中、对比与标注必须在主画布单步直达",
                ],
                "dont_rules": [
                    "严禁在光谱曲线上方弹出遮挡视线的分步 Agree 审批队列",
                    "严禁将用户未回复或默认回车当作知情同意",
                ],
                "signature_or_schema": None,
                "postconditions": [],
                "intent_refs": ["INT-001", "INT-002"],
                "plan_refs": ["LT-001", "WP-001", "WP-002"],
                "knowledge_debt_refs": [],
                "governs_scripts": ["web/SpectralCanvas.ts", "src/workbench_api.py"],
                "verified_by_scripts": ["tests/test_workbench.py"],
            },
            "# SPEC-001 · 核心光谱画布零模态阻塞铁律\n\n由 `INT-001` 与认知原型对比实验固化而成的顶层常驻红线。",
        ),
        (
            {
                "id": "SPEC-002",
                "title": "统一谱峰可寻址标识词典 (PeakHandle)",
                "kind": "glossary",
                "status": "enforced",
                "enforcement": "canonical_term",
                "updated": "2026-11-24",
                "summary": "全栈代码、持久化存储与人机对话统一使用 PeakHandle (PK-###) 指代可寻址谱峰，严禁同义词混用。",
                "parent": "SPEC-001",
                "depends_on": [],
                "enables": ["SPEC-003"],
                "validates": [],
                "supersedes": [],
                "conflicts_with": [],
                "canonical_term": "PeakHandle (PK-###)",
                "forbidden_aliases": ["WaveItem", "LineCursor", "PeakIdx"],
                "do_rules": [
                    "前后端接口与持久层统一采用 PeakHandle 命名及 PK-### 稳定格式 ID",
                ],
                "dont_rules": [
                    "严禁在模块中自造 WaveItem、LineCursor、PeakIdx 等同义混名",
                    "严禁拿裸波长浮点数或数组下标充当跨会话主键",
                ],
                "signature_or_schema": None,
                "postconditions": [],
                "intent_refs": ["INT-003"],
                "plan_refs": ["MT-002", "WP-004"],
                "knowledge_debt_refs": [],
                "governs_scripts": ["src/spectral_store.py", "web/SpectralCanvas.ts"],
                "verified_by_scripts": ["tests/test_workbench.py"],
            },
            "# SPEC-002 · 统一领域术语表：PeakHandle\n\n消除前后端与对话中的概念漂移。",
        ),
        (
            {
                "id": "SPEC-003",
                "title": "建筑极简柔和视觉与模块单向解耦开发标准",
                "kind": "standard",
                "status": "enforced",
                "enforcement": "must",
                "updated": "2026-11-24",
                "summary": "界面遵循暖灰纸感低视觉疲劳色板，后端存储模块与分拣模块保持单向零循环依赖。",
                "parent": "SPEC-001",
                "depends_on": [],
                "enables": [],
                "validates": [],
                "supersedes": ["SPEC-005"],
                "conflicts_with": [],
                "canonical_term": None,
                "forbidden_aliases": [],
                "do_rules": [
                    "界面背景采用暖灰纸张色 (#F6F6F4) 与低饱和度语义色",
                    "由上层会话入口 (workbench_api.py) 单向组合存储层与分拣层",
                ],
                "dont_rules": [
                    "严禁引入高饱和荧光色或闪烁动画干扰谱线判读",
                    "严禁在 spectral_store.py 与 triage_gate.py 之间产生相互 import",
                ],
                "signature_or_schema": None,
                "postconditions": [],
                "intent_refs": ["INT-001"],
                "plan_refs": ["MT-001", "ST-001"],
                "knowledge_debt_refs": [],
                "governs_scripts": ["web/SpectralCanvas.ts", "src/spectral_store.py", "src/triage_gate.py"],
                "verified_by_scripts": [],
            },
            "# SPEC-003 · 视觉与模块分层开发标准\n\n替代早期允许黑盒隐式吞没规则的 `SPEC-005`。",
        ),
        (
            {
                "id": "SPEC-004",
                "title": "三态技术分拣闸门与知识债状态机契约",
                "kind": "contract",
                "status": "enforced",
                "enforcement": "must",
                "updated": "2026-11-24",
                "summary": "规定 classify_disclosure 输入输出契约及知识债 open -> affirmed | rejected 状态流转后置条件。",
                "parent": "SPEC-001",
                "depends_on": ["SPEC-002"],
                "enables": [],
                "validates": ["SPEC-001"],
                "supersedes": [],
                "conflicts_with": ["SPEC-005"],
                "canonical_term": None,
                "forbidden_aliases": [],
                "do_rules": [],
                "dont_rules": [],
                "signature_or_schema": "classify_disclosure(term: str, choice: 'understood_agreed' | 'not_understood_prototype' | 'disagreed_counterproposal') -> {term: str, choice: str, bookmark: bool}",
                "postconditions": [
                    "当且仅当 choice == 'not_understood_prototype' 时返回 bookmark == True",
                    "遇到未知 choice 枚举必须立即抛出 ValueError，严禁静默降级为同意",
                    "关联 KD 书签状态仅允许 open -> affirmed | rejected 显式重审迁移",
                ],
                "intent_refs": ["INT-002", "INT-005"],
                "plan_refs": ["WP-002", "WP-006"],
                "knowledge_debt_refs": ["KD-001", "KD-002"],
                "governs_scripts": ["src/triage_gate.py", "src/workbench_api.py"],
                "verified_by_scripts": ["tests/test_workbench.py"],
            },
            "# SPEC-004 · 三态分拣与书签契约\n\n由 `tests/test_workbench.py` 持续自动化验证。",
        ),
        (
            {
                "id": "SPEC-005",
                "title": "废止旧规范：按内部风险分静默省略技术披露",
                "kind": "standard",
                "status": "superseded",
                "enforcement": "should",
                "updated": "2026-11-24",
                "summary": "早期草拟标准：允许 Agent 自行评估风险低于阈值时跳过全部技术栈说明（因违背知情权废止）。",
                "parent": "SPEC-001",
                "depends_on": [],
                "enables": [],
                "validates": [],
                "supersedes": [],
                "conflicts_with": ["SPEC-004"],
                "alternative_of": "SPEC-003",
                "canonical_term": None,
                "forbidden_aliases": [],
                "do_rules": [],
                "dont_rules": ["已废止：不得静默隐藏技术选型"],
                "signature_or_schema": None,
                "postconditions": [],
                "intent_refs": ["INT-004"],
                "plan_refs": ["WP-003"],
                "knowledge_debt_refs": [],
                "governs_scripts": [],
                "verified_by_scripts": [],
            },
            "# SPEC-005 · 废止旧规范\n\n与 `SPEC-004` 三态分拣契约冲突，已由 `SPEC-003` 正式替代。",
        ),
    ]
    for meta, body in specs:
        (spec_root / f"{meta['id']}.md").write_text(
            format_front_matter(meta, body), encoding="utf-8"
        )

    # 4. Seed Knowledge Debt Bookmarks
    kd_root = target / "_aiHumanInteract" / "knowledge-debt" / "nodes"
    kd_root.mkdir(parents=True, exist_ok=True)
    kds = [
        (
            {
                "id": "KD-001",
                "term": "Hebbian Spreading Activation (Base + Flip 双路激活检索)",
                "kind": "reasoning_gap",
                "status": "open",
                "triage_mode": "not_understood_prototype",
                "updated": "2026-11-24",
                "intent_refs": ["INT-002"],
                "spec_refs": ["SPEC-004"],
                "plan_refs": ["WP-002"],
                "script_refs": ["src/triage_gate.py", "src/workbench_api.py"],
                "revisit_when": "当多跳检索召回过多无关联想节点，或准备固化突触衰减超参数时",
                "resolution_note": None,
                "counterproposal": None,
            },
            "# KD-001 · Hebbian Spreading Activation\n\n"
            "## Understanding Gap\n\n暂未深入核验扩散权重 beta=0.22 与翻转名额上限对长周期噪声的影响，先在可逆原型中试用。\n\n"
            "## Technical Declaration & Cost if Wrong\n\n在基础向量检索之外沿共激活边扩散召回关联节点；若参数失当仅影响推荐排序，可随时清零重建 `_aiHumanInteract/hebbian/associations.json`。\n\n"
            "## Revisit Trigger & Evidence Needed\n\n对比开启与关闭 Flip 通路在跨图查询上的命中率。",
        ),
        (
            {
                "id": "KD-002",
                "term": "Append-Only Event Sourcing 状态事件溯源存储",
                "kind": "comparison_gap",
                "status": "open",
                "triage_mode": "not_understood_prototype",
                "updated": "2026-11-24",
                "intent_refs": ["INT-003"],
                "plan_refs": ["WP-005"],
                "script_refs": ["src/spectral_store.py", "src/event_replay_audit.py"],
                "revisit_when": "当普通 JSON 快照无法满足多协作者谱峰标注冲突回溯，或准备编写 src/event_replay_audit.py 时",
                "resolution_note": None,
                "counterproposal": None,
            },
            "# KD-002 · Append-Only Event Sourcing\n\n"
            "## Understanding Gap\n\n还不确定科研单人/双人场景是否值得承担事件流 Schema 演进的复杂度。\n\n"
            "## Technical Declaration & Cost if Wrong\n\n若全面引入事件溯源，后续修改谱峰数据结构需维护投影迁移器（高锁定成本）；当前 `WP-004` 先用简单键值存储隔离风险。",
        ),
        (
            {
                "id": "KD-003",
                "term": "Apple Silicon MLX 4-bit 端侧量化嵌入 (Qwen3-Embedding-0.6B)",
                "kind": "concept",
                "status": "affirmed",
                "triage_mode": "understood_agreed",
                "updated": "2026-11-24",
                "intent_refs": ["INT-001"],
                "plan_refs": ["WP-001"],
                "script_refs": ["src/workbench_api.py"],
                "revisit_when": "迁移至无 Metal GPU 的 Linux 容器环境时验证自动降级通路",
                "resolution_note": "实测 M1 8GB 内存仅占 ~350MB 且热启动编码 0.26s，确认采用并保留标准库哈希降级。",
                "counterproposal": None,
            },
            "# KD-003 · Apple Silicon MLX 4-bit 端侧嵌入\n\n"
            "## Understanding Gap\n\n最初担心本地跑大模型嵌入会拖慢 8GB 笔记本。\n\n"
            "## Technical Declaration & Cost if Wrong\n\n采用 4-bit DWQ 量化模型本地推理并配合内容哈希缓存，零外部 API 隐私泄露且支持无依赖回退。\n\n"
            "## Resolution & Graph Impact (2026-11-24)\n\n- **Verdict:** `affirmed`\n- **Owner note:** 实测内存与延迟完全达标，取消知识债并确认为正式方案。",
        ),
    ]
    for meta, body in kds:
        (kd_root / f"{meta['id']}.md").write_text(
            format_front_matter(meta, body), encoding="utf-8"
        )

    # 5. Seed Plan Graph v4 nodes & Context-Separated Substantive Evaluations (100% compliant with validate.py!)
    plan_root = target / "_aiHumanInteract" / "plan"
    evaluations = [
        (
            {
                "id": "EVAL-001",
                "title": "显式三态分拣闸门 vs. 启发式静默跳过对比评鉴",
                "kind": "alternative_comparison",
                "verdict": "selected_winner",
                "perspective": "认知心理学与高频光谱实验员视角",
                "reviewer_mode": "joint",
                "updated": "2026-11-24",
                "summary": "对照两份认知原型后确认：侧栏三态分拣（WP-002）既保持画布视线连续，又为未知技术保留可推翻的 KD 书签；静默黑盒跳过（WP-003）剥夺知情权且导致后期无法定向反悔。",
                "evaluates_intents": ["INT-001", "INT-002"],
                "evaluates_specs": ["SPEC-001", "SPEC-004"],
                "evaluates_plans": ["WP-002", "WP-003"],
                "evaluates_scripts": ["src/triage_gate.py"],
                "preserved_qualities": [
                    "操作科学对象应像拨动实体仪器一样直接连贯，不退化为管理弹窗",
                    "诚实记录未知，绝不把沉默或顺从伪装成技术背书",
                ],
                "at_risk_qualities": [],
                "evidence_refs": [
                    "_aiHumanInteract/intent/prototypes/direct-canvas.svg",
                    "_aiHumanInteract/intent/prototypes/modal-queue.svg",
                ],
                "recommended_action": "选定 WP-002 作为正式技术分拣路径，将 WP-003 标记为 superseded。",
            },
            "# EVAL-001 · 三态分拣闸门与黑盒静默跳过方案比选\n\n"
            "基于共享目标基线对比 `WP-002` 与 `WP-003`，结合 `direct-canvas.svg` / `modal-queue.svg` 物理旋转实验完成裁决。",
        ),
        (
            {
                "id": "EVAL-002",
                "title": "主画布零模态阻塞与建筑极简解耦标准独立审阅",
                "kind": "quality_review",
                "verdict": "pass",
                "perspective": "前端直接操作体验与架构解耦审阅子代理",
                "reviewer_mode": "browser_subagent",
                "updated": "2026-11-25",
                "summary": "独立子代理核验确认：SpectralCanvas.ts 谱峰点选单步直达无弹窗遮挡，workbench_api.py 单向编排存储层与分拣层且零循环依赖。",
                "evaluates_intents": ["INT-001", "INT-005"],
                "evaluates_specs": ["SPEC-001", "SPEC-003"],
                "evaluates_plans": ["WP-001", "WP-006"],
                "evaluates_scripts": ["web/SpectralCanvas.ts", "src/workbench_api.py"],
                "preserved_qualities": [
                    "谱峰选中、对比与标注在主画布单步直达，零模态审批队列",
                    "存储模块 spectral_store.py 与分拣模块 triage_gate.py 严格保持单向零循环依赖",
                ],
                "at_risk_qualities": [],
                "evidence_refs": [
                    "_aiHumanInteract/intent/prototypes/direct-canvas.svg",
                    "web/SpectralCanvas.ts",
                ],
                "recommended_action": None,
            },
            "# EVAL-002 · 直接画布与视觉/架构解耦标准独立审阅\n\n"
            "编码完成后由隔离上下文子代理对照 `INT-001` 用户原话及 `SPEC-001` / `SPEC-003` 红线独立审阅通过。",
        ),
        (
            {
                "id": "EVAL-003",
                "title": "轻量谱峰键值存储与多协作者并发审计边界评鉴",
                "kind": "spec_audit",
                "verdict": "concerns",
                "perspective": "科研多协作者数据可靠性与可审计视角",
                "reviewer_mode": "isolated_subagent",
                "updated": "2026-11-25",
                "summary": "形式测试已通过且严格遵循 PeakHandle (PK-###) 命名，但单快照字典覆写在多人异步修改同一谱峰备注时无法回溯被覆盖的中间推理。",
                "evaluates_intents": ["INT-003"],
                "evaluates_specs": ["SPEC-002"],
                "evaluates_plans": ["WP-004", "WP-005"],
                "evaluates_scripts": ["src/spectral_store.py"],
                "preserved_qualities": [
                    "恢复上下文轻快透明，不引入笨重的运维负担",
                    "全栈严格统一采用 PeakHandle (PK-###) 标识，未混入 WaveItem 等禁用别名",
                ],
                "at_risk_qualities": [
                    "多人协作编辑同一 PK-### 时仅保留最后一次 upsert 快照，缺乏冲突审计轨迹（受 KD-002 书签监控）",
                ],
                "evidence_refs": [
                    "src/spectral_store.py",
                    "_aiHumanInteract/knowledge-debt/nodes/KD-002.md",
                ],
                "recommended_action": "单人研究阶段维持 WP-004 轻量快照；若后续出现双人标注冲突，立即触发 KD-002 重审以决定是否启动 WP-005。",
            },
            "# EVAL-003 · 谱峰存储规范与多协作者审计边界评鉴\n\n"
            "典型演示：**形式验证通过（`✓ 实测`）并不等于内容品质无虞**——独立视角子代理识别出多人协作下的覆写盲区并显式挂接 `KD-002` 触发条件。",
        ),
    ]
    for ev_meta, ev_body in evaluations:
        (plan_root / "evaluations" / f"{ev_meta['id']}.md").write_text(
            format_front_matter(ev_meta, ev_body), encoding="utf-8"
        )

    plan_nodes = [
        (
            "long-term",
            {
                "id": "LT-001",
                "title": "交付低摩擦、可追溯的科学光谱协同工作台",
                "level": "long-term",
                "status": "in_progress",
                "updated": "2026-11-24",
                "parent": None,
                "depends_on": [],
                "enables": [],
                "objective": "让科研人员通过直接画布交互与可回溯知识债机制高效完成光谱特征探索。",
                "deliverables": ["直接操作光谱画布与后端会话接口", "三态技术声明与知识债追踪闭环"],
                "acceptance": ["核心谱峰交互零模态审批弹窗阻塞", "所有未确认技术选型均可追溯至 KD 书签"],
                "source_requirement": "_aiHumanInteract/intent/nodes/INT-001.md",
                "context": {
                    "problem": "传统对话式 Agent 每步抛出技术审批导致严重思维摩擦与伪同意。",
                    "invariants": ["不把沉默或顺从当作执行授权", "单一决策真源，视图自动生成"],
                    "non_goals": ["首期不接入外部商业云数据库"],
                },
                "qualities": ["像拨动实体仪器一样直接连贯，不退化为管理弹窗"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/long-term/LT-001.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-001.md"],
                    "code": ["src/workbench_api.py"],
                },
                "evidence": [],
            },
            "# LT-001 · 科学光谱协同工作台\n\n顶层长期目标，承接 `INT-001`。",
        ),
        (
            "mid-term",
            {
                "id": "MT-001",
                "title": "建立直接画布交互与认知分拣闸门",
                "level": "mid-term",
                "status": "in_progress",
                "updated": "2026-11-24",
                "parent": "LT-001",
                "depends_on": [],
                "enables": ["MT-002"],
                "objective": "实现无模态打断的谱峰选择画布与三态技术声明分拣模块。",
                "deliverables": ["前端直接选择画布组件", "后端三态技术分拣闸门"],
                "acceptance": ["谱峰点击直接更新选中态", "三态分拣准确识别需挂入 KD 的条目"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/mid-term/MT-001.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-002.md"],
                    "code": ["web/SpectralCanvas.ts", "src/triage_gate.py"],
                },
                "evidence": [],
            },
            "# MT-001 · 直接画布交互与认知分拣闸门",
        ),
        (
            "mid-term",
            {
                "id": "MT-002",
                "title": "实现跨会话谱峰持久存储与可选审计回放",
                "level": "mid-term",
                "status": "proposed",
                "updated": "2026-11-24",
                "parent": "LT-001",
                "depends_on": [],
                "enables": [],
                "objective": "保证谱峰 ID 在会话切换与压缩恢复后稳定可寻址。",
                "deliverables": ["轻量谱峰特征存储模块", "按需启用的事件回放审计模块"],
                "acceptance": ["重启会话后相同 `PK-###` 仍可由画布与 Agent 共同引用"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/mid-term/MT-002.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-003.md"],
                    "code": ["src/spectral_store.py", "src/event_replay_audit.py"],
                },
                "evidence": [],
            },
            "# MT-002 · 跨会话谱峰持久存储与可选审计回放",
        ),
        (
            "short-term",
            {
                "id": "ST-001",
                "title": "落地直接操作画布与三态技术分拣核心",
                "level": "short-term",
                "status": "in_progress",
                "updated": "2026-11-24",
                "parent": "MT-001",
                "depends_on": [],
                "enables": [],
                "objective": "完成画布组件与三态分拣受控方案比选落地。",
                "deliverables": ["`web/SpectralCanvas.ts`", "`src/triage_gate.py`"],
                "acceptance": ["单元测试验证三态分拣书签触发逻辑通过"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/short-term/ST-001.md"],
                    "code": ["web/SpectralCanvas.ts", "src/triage_gate.py"],
                },
                "evidence": [],
            },
            "# ST-001 · 直接操作画布与三态技术分拣核心",
        ),
        (
            "short-term",
            {
                "id": "ST-002",
                "title": "构建谱峰存储与审计扩展点",
                "level": "short-term",
                "status": "ready",
                "updated": "2026-11-24",
                "parent": "MT-002",
                "depends_on": [],
                "enables": [],
                "objective": "先交付可逆键值谱峰存储，并将事件回放模块保持在待重审边界后。",
                "deliverables": ["`src/spectral_store.py`", "规划中的 `src/event_replay_audit.py`"],
                "acceptance": ["基础谱峰读写通过测试，重型事件溯源在 KD-002 确认前不强行耦合"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/short-term/ST-002.md"],
                    "code": ["src/spectral_store.py", "src/event_replay_audit.py"],
                },
                "evidence": [],
            },
            "# ST-002 · 构建谱峰存储与审计扩展点",
        ),
        (
            "work-package",
            {
                "id": "WP-001",
                "title": "实现光谱谱峰直接选中画布与工作台会话入口",
                "level": "work-package",
                "status": "done",
                "updated": "2026-11-24",
                "parent": "ST-001",
                "depends_on": [],
                "enables": ["WP-004"],
                "objective": "提供零模态弹窗阻塞的谱峰直接选中句柄与后端会话编排入口。",
                "deliverables": ["`web/SpectralCanvas.ts` 直接选中函数", "`src/workbench_api.py` 会话入口"],
                "acceptance": ["调用 `inspect_and_tag` 可一次完成谱峰记录与分拣状态返回"],
                "source_requirement": "_aiHumanInteract/intent/nodes/INT-001.md",
                "links": {
                    "plan": ["_aiHumanInteract/plan/work-package/WP-001.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-001.md"],
                    "spec": ["_aiHumanInteract/specs/nodes/SPEC-001.md", "_aiHumanInteract/specs/nodes/SPEC-003.md"],
                    "prototype": ["_aiHumanInteract/intent/prototypes/direct-canvas.svg"],
                    "code": ["web/SpectralCanvas.ts", "src/workbench_api.py"],
                    "tests": ["tests/test_workbench.py"],
                },
                "evidence": ["src/workbench_api.py", "tests/test_workbench.py"],
            },
            "## Objective\n\n提供零弹窗阻塞的直接谱峰操作体验。\n\n"
            "## Planned work\n\n实现前端 `SpectralCanvas.ts` 与后端 `WorkbenchSession`。\n\n"
            "## Decisions\n\n依据认知原型 `direct-canvas.svg` 保留直接操作品质。\n\n"
            "## Completion\n\n已完成并通过单元测试。\n\n"
            "## Evidence\n\n见 `src/workbench_api.py` 与 `tests/test_workbench.py`。",
        ),
        (
            "work-package",
            {
                "id": "WP-002",
                "title": "采用显式三态技术分拣闸门连接知识债书签",
                "level": "work-package",
                "status": "in_progress",
                "updated": "2026-11-24",
                "parent": "ST-001",
                "depends_on": ["WP-001"],
                "enables": [],
                "objective": "在不强迫非完全技术能力责任人盲目点 Agree 的前提下维护技术知情权。",
                "approach": "显式三态分类（理解同意 / 暂存KD先做原型 / 否决提新观点）并联动赫布关联索引",
                "deliverables": ["`src/triage_gate.py` 三态分拣器"],
                "acceptance": ["选择 `not_understood_prototype` 时准确标记 `bookmark=True`"],
                "source_requirement": "_aiHumanInteract/intent/nodes/INT-002.md",
                "context": {
                    "invariants": ["不把沉默或顺从当作执行授权"],
                },
                "links": {
                    "plan": ["_aiHumanInteract/plan/work-package/WP-002.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-002.md"],
                    "spec": ["_aiHumanInteract/specs/nodes/SPEC-001.md", "_aiHumanInteract/specs/nodes/SPEC-004.md"],
                    "knowledge_debt": ["_aiHumanInteract/knowledge-debt/nodes/KD-001.md"],
                    "evaluation": ["_aiHumanInteract/plan/evaluations/EVAL-001.md"],
                    "code": ["src/triage_gate.py"],
                },
                "evidence": [],
            },
            "## Objective\n\n维护技术知情权并消除伪 Agree。\n\n"
            "## Planned work\n\n实现 `classify_disclosure` 并与 `KD-001` 书签联动。\n\n"
            "## Decisions\n\n选定显式三态分拣，替代 `WP-003` 的黑盒风险自动放行。\n\n"
            "## Completion\n\n核心代码已就位，待赫布检索参数实测后收尾。\n\n"
            "## Evidence\n\n待补充运行报告。",
        ),
        (
            "work-package",
            {
                "id": "WP-003",
                "title": "备选方案：基于启发式风险分静默跳过技术声明",
                "level": "work-package",
                "status": "superseded",
                "updated": "2026-11-24",
                "parent": "ST-001",
                "depends_on": [],
                "enables": [],
                "conflicts_with": ["WP-005"],
                "alternative_of": "WP-002",
                "objective": "在不强迫非完全技术能力责任人盲目点 Agree 的前提下维护技术知情权。",
                "approach": "模型内部估算风险分，低于阈值时完全隐藏技术栈声明",
                "deliverables": ["启发式静默过滤规则评估记录"],
                "acceptance": ["对照评估明确其对用户技术知情权的影响"],
                "source_requirement": "_aiHumanInteract/intent/nodes/INT-002.md",
                "context": {
                    "invariants": ["不把沉默或顺从当作执行授权"],
                },
                "links": {
                    "plan": ["_aiHumanInteract/plan/work-package/WP-003.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-002.md"],
                    "evaluation": ["_aiHumanInteract/plan/evaluations/EVAL-001.md"],
                },
                "evidence": ["_aiHumanInteract/plan/evaluations/EVAL-001.md"],
            },
            "## Objective\n\n对照评估静默跳过声明的可行性。\n\n"
            "## Planned work\n\n评估隐式跳过对后期重审的影响。\n\n"
            "## Decisions\n\n因剥夺用户技术知情权被 `WP-002` 替代。\n\n"
            "## Completion\n\n已由 `WP-002` 替代（Superseded）。\n\n"
            "## Evidence\n\n见 `EVAL-001.md`。",
        ),
        (
            "work-package",
            {
                "id": "WP-004",
                "title": "落地轻量键值谱峰特征持久存储",
                "level": "work-package",
                "status": "done",
                "updated": "2026-11-24",
                "parent": "ST-002",
                "depends_on": [],
                "enables": [],
                "supersedes": ["WP-003"],
                "objective": "用最小可逆结构持久化 `PK-###` 波长与备注信息。",
                "deliverables": ["`src/spectral_store.py`"],
                "acceptance": ["支持按稳定 `feature_id` 写入与读取谱峰记录"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/work-package/WP-004.md"],
                    "spec": ["_aiHumanInteract/specs/nodes/SPEC-002.md"],
                    "code": ["src/spectral_store.py"],
                    "tests": ["tests/test_workbench.py"],
                },
                "evidence": ["src/spectral_store.py", "tests/test_workbench.py"],
            },
            "## Objective\n\n提供可逆轻量谱峰存储。\n\n"
            "## Planned work\n\n实现 `SpectralFeatureStore`。\n\n"
            "## Decisions\n\n在 `KD-002` 未重审前不引入复杂事件流。\n\n"
            "## Completion\n\n已完成。\n\n"
            "## Evidence\n\n见 `src/spectral_store.py`。",
        ),
        (
            "work-package",
            {
                "id": "WP-005",
                "title": "构建追加式事件溯源回放审计器（受 KD-002 书签约束）",
                "level": "work-package",
                "status": "proposed",
                "updated": "2026-11-24",
                "parent": "ST-002",
                "depends_on": ["WP-004"],
                "enables": [],
                "conflicts_with": ["WP-003"],
                "objective": "在确有跨版本严格回放需求时提供谱峰变更事件日志重放。",
                "deliverables": ["`src/event_replay_audit.py`"],
                "acceptance": ["支持按时间戳重放任意历史谱峰状态"],
                "links": {
                    "plan": ["_aiHumanInteract/plan/work-package/WP-005.md"],
                    "knowledge_debt": ["_aiHumanInteract/knowledge-debt/nodes/KD-002.md"],
                    "code": ["src/event_replay_audit.py"],
                },
                "evidence": [],
            },
            "## Objective\n\n按需提供事件级历史回放。\n\n"
            "## Planned work\n\n待 `KD-002` 触发重审后决定是否实施 `src/event_replay_audit.py`。\n\n"
            "## Decisions\n\n当前保持 `proposed`，与静默跳过声明的 `WP-003` 架构冲突；若用户在实践中否定 `KD-002` 则重组为轻量快照导出。\n\n"
            "## Completion\n\n尚未开始。\n\n"
            "## Evidence\n\n暂无。",
        ),
        (
            "work-package",
            {
                "id": "WP-006",
                "title": "端到端验证直接画布会话与三态分拣契约",
                "level": "work-package",
                "status": "done",
                "updated": "2026-11-24",
                "parent": "ST-001",
                "depends_on": ["WP-001"],
                "enables": [],
                "validates": ["WP-001", "WP-002"],
                "objective": "通过自动化回归用例验证直接谱峰标记与知识债书签触发行为。",
                "deliverables": ["`tests/test_workbench.py` 端到端契约测试"],
                "acceptance": ["执行单元测试通过并确认 `not_understood_prototype` 自动挂起书签"],
                "source_requirement": "_aiHumanInteract/intent/nodes/INT-005.md",
                "links": {
                    "plan": ["_aiHumanInteract/plan/work-package/WP-006.md"],
                    "intent": ["_aiHumanInteract/intent/nodes/INT-005.md"],
                    "spec": ["_aiHumanInteract/specs/nodes/SPEC-001.md", "_aiHumanInteract/specs/nodes/SPEC-004.md"],
                    "code": ["src/workbench_api.py", "src/triage_gate.py"],
                    "tests": ["tests/test_workbench.py"],
                },
                "evidence": ["tests/test_workbench.py"],
            },
            "## Objective\n\n验证直接画布与三态分拣闭环。\n\n"
            "## Planned work\n\n编写并执行 `WorkbenchTests.test_provisional_bookmark_flow`。\n\n"
            "## Decisions\n\n作为独立验证工作包显式声明 `validates: [WP-001, WP-002]`。\n\n"
            "## Completion\n\n全部断言通过。\n\n"
            "## Evidence\n\n见 `tests/test_workbench.py`。",
        ),
    ]

    # Fix supersession relationship cleanly: WP-002 supersedes WP-003!
    for level_dir, meta, body in plan_nodes:
        if meta["id"] == "WP-002":
            meta["supersedes"] = ["WP-003"]
        if meta["id"] == "WP-004":
            meta.pop("supersedes", None)
        out = plan_root / level_dir / f"{meta['id']}.md"
        out.write_text(format_front_matter(meta, body), encoding="utf-8")

    (target / "README.md").write_text(
        "# Spectral Workbench — PtM Five-Graph Worked Example\n\n"
        "Demonstrates Intent Graph (`intent/`), Spec Graph (`specs/`), Plan Graph v4 (`plan/`), "
        "Knowledge Debt bookmarks (`knowledge-debt/`), AST Scripts Graph (`scripts/`), "
        "Dual-Track Formal Verification (`scripts/verification-status.json`) & Context-Separated "
        "Evaluations (`plan/evaluations/EVAL-###.md`), MLX on-device Hebbian associative retrieval "
        "(`hebbian/`), Subagent Portrait in `AGENTS.md`, and the interactive Three-Stratum Studio "
        "(`_aiHumanInteract/studio/index.html`).\n",
        encoding="utf-8",
    )

    # 6. Seed multiplexed multi-topic dialogue turns (`Turn -> Span -> Thread` disentanglement)
    ep_store = EpisodicMemoryStore(target, backend_name="hash")
    interleaved_turns = [
        {
            "turn_id": "TURN-0001",
            "session_id": "SES-DESIGN-01",
            "turn_index": 1,
            "timestamp": "2026-11-24T09:10:00",
            "user_text": (
                "1. 我想让这个科学光谱 Agent 更快，像在实验台上直接拨动旋钮看谱线一样顺手，别每次操作都弹确认窗。\n"
                "2. 遇到我不懂的底层算法别让我一直盲目点 Agree，先记下来把原型跑通，等我看到效果再决定留不留。\n"
                "3. 下周回来继续看同一组光谱时，不管是键盘快捷键还是 Agent 都要能直接指到同一个谱峰特征。"
            ),
            "assistant_text": (
                "1. **直接画布操作（消除弹窗）**：建议将“更快”锚定为缩短从意图到视觉反馈的认知回路（IV-3），在主画布直接点选谱峰，取消模态审批流。\n"
                "2. **三态技术分拣与知识债书签**：对底层技术声明提供“理解同意 / 暂不理解先做原型记入 KD / 否决提新观点”三态选择，杜绝伪 Agree。\n"
                "3. **跨会话可寻址谱峰标识**：为每个谱峰分配跨会话稳定的 `PK-###` 标识，供前端画布与后端存储共同寻址。"
            ),
        },
        {
            "turn_id": "TURN-0002",
            "session_id": "SES-DESIGN-01",
            "turn_index": 2,
            "timestamp": "2026-11-24T09:18:00",
            "user_text": (
                "关于第1点：直接画布和传统弹窗队列光靠文字描述我怕理解有偏差，能不能画两张轻量对比草图让我直观看看？\n\n"
                "关于第3点：跨会话谱峰存储如果直接上 Event Sourcing 事件溯源会不会太重？干脆先做简单键值快照，把事件溯源记进知识债 KD-002 观察吧。\n\n"
                "另外突然想到个新问题：代码里有人把谱峰叫 WaveItem、有人叫 LineCursor，能不能立一条常驻术语规范强制统一成 PeakHandle？"
            ),
            "assistant_text": (
                "### 1. 两份认知原型 SVG 对照（Physical Rotation）\n"
                "已生成 `direct-canvas.svg`（主画布谱峰直选 + 侧栏非阻塞分拣条）与 `modal-queue.svg`（传统遮挡式分步弹窗）供直观比选。\n\n"
                "### 2. 轻量谱峰键值存储与 KD-002 书签边界\n"
                "完全赞同：在 `WP-004` 先落地 `SpectralFeatureStore` 轻量字典快照，将追加式事件溯源挂入 `KD-002`（待多人并发覆写冲突出现时再重审 `WP-005`）。\n\n"
                "### 3. 统一领域术语规范 PeakHandle (SPEC-002)\n"
                "将 `PeakHandle (PK-###)` 固化为 `SPEC-002` 标准词（Glossary），并将 `WaveItem`、`LineCursor`、`PeakIdx` 列入禁用别名。"
            ),
        },
        {
            "turn_id": "TURN-0003",
            "session_id": "SES-DESIGN-01",
            "turn_index": 3,
            "timestamp": "2026-11-24T09:26:00",
            "user_text": (
                "1. 看了两张 SVG 原型太清楚了，一眼选直接画布方案 A！请把主画布零模态阻塞固化成顶层铁律 SPEC-001 并落地 WP-001。\n"
                "2. 关于第2点的三态技术分拣（THR-002）：结合第1点侧栏非阻塞的结论，把 classify_disclosure 写成契约 SPEC-004 并配单元测试守门（WP-002 / WP-006）。"
            ),
            "assistant_text": (
                "1. **固化零弹窗铁律 SPEC-001 与 WP-001**：已将直接画布与显式授权写入 `INT-001`、`SPEC-001` 及 `WP-001`。\n"
                "2. **落地三态分拣契约 SPEC-004 与测试守门**：已建立 `SPEC-004` 后置条件契约、`WP-002` 实现及 `WP-006`（`tests/test_workbench.py`）自动化回归测试，并关联 `KD-001`。"
            ),
        },
    ]
    for t_rec in interleaved_turns:
        ep_store.ingest_turn(
            user_text=t_rec["user_text"],
            assistant_text=t_rec["assistant_text"],
            session_id=t_rec["session_id"],
            timestamp=t_rec["timestamp"],
            turn_id=t_rec["turn_id"],
            turn_index=t_rec["turn_index"],
            append_portable_jsonl=True,
        )

    # Fold settled threads (`THR-001`, `THR-002`, `THR-004`) into crisp 1-line capsules,
    # keeping `THR-003` (multi-editor replay audit question) `active`!
    ep_store.fold_thread(
        "THR-001",
        status="crystallized",
        title="主画布谱峰零弹窗直接操作与原型比选",
        capsule_summary="经 IV-3 概念澄清与两份 SVG 认知原型对照，否决模态审批弹窗，确立主画布谱峰直选并固化为 SPEC-001 与 WP-001。",
        node_refs=["INT-001", "SPEC-001", "SPEC-003", "WP-001"],
    )
    ep_store.fold_thread(
        "THR-002",
        status="crystallized",
        title="三态技术披露分拣闸门与拒绝伪同意",
        capsule_summary="针对未知底层技术采用“理解同意 / 暂存 KD 先做原型 / 否决提新观点”侧栏分拣，固化为契约 SPEC-004 与 WP-002/WP-006。",
        node_refs=["INT-002", "INT-005", "SPEC-004", "WP-002", "WP-006", "KD-001"],
    )
    ep_store.fold_thread(
        "THR-003",
        status="active",
        title="跨会话 PK-### 快照存储与多人事件溯源权衡",
        capsule_summary="首期采用轻量字典快照（WP-004），多人并发覆写回放需求暂挂 KD-002 持续观察（关联 EVAL-003 存疑项）。",
        node_refs=["INT-003", "WP-004", "WP-005", "KD-002"],
    )
    ep_store.fold_thread(
        "THR-004",
        status="crystallized",
        title="统一领域术语 PeakHandle 与禁用同义混名",
        capsule_summary="全栈强制统一使用 PeakHandle (PK-###)，明令禁用 WaveItem、LineCursor、PeakIdx，固化为 SPEC-002。",
        node_refs=["SPEC-002"],
    )

    # 6b. Seed Stage & User-Directed Synthesis Chronicles (`_aiHumanInteract/syntheses/SYN-###.md`)
    syn_root = target / "_aiHumanInteract" / "syntheses"
    syn_root.mkdir(parents=True, exist_ok=True)
    syntheses = [
        (
            {
                "schema_version": SYNTHESIS_SCHEMA,
                "id": "SYN-001",
                "title": "第一阶段志：从“更快操作”模糊直觉到零弹窗画布与诚实三态分拣",
                "kind": "stage_milestone",
                "status": "endorsed",
                "trigger_mode": "milestone_boundary",
                "user_prompt": None,
                "updated": "2026-11-25",
                "endorsed_date": "2026-11-25",
                "endorsement_note": "第一阶段 ST-001 完结复盘确证：保留物理旋转选型脉络与 KD-001 开放边界。",
                "summary": "记录“更快”一词经概念变体拆解与两份 SVG 认知原型对照后，如何确立零模态直选画布（SPEC-001）与拒绝伪同意的三态技术分拣契约（SPEC-004），并清偿端侧嵌入顾虑（KD-003）。",
                "origin_question": "如何让科学光谱工作台像拨动实体仪器旋钮般顺手，同时避免责任人对不熟悉的底层技术被迫盲目点 Agree？",
                "pivotal_shifts": [
                    "概念重锚（INT-001）：将“更快”从单纯推理吞吐量（IV-1）澄清为缩短意图到视觉反馈的直接认知回路（IV-3）。",
                    "物理旋转裁决（EVAL-001）：对照 direct-canvas.svg 与 modal-queue.svg 后，否决遮挡视线的审批队列与静默黑盒跳过（WP-003/SPEC-005），确立主画布直选 + 侧栏非阻塞三态声明（WP-001/WP-002）。",
                    "实测消解顾虑（KD-003）：Apple Silicon 4-bit 量化嵌入实测仅占 ~350MB 内存且热编码 0.26s，正式取消 KD-003 知识债。",
                ],
                "crystallized_conclusions": [
                    "顶层红线 SPEC-001：主画布零模态阻塞，且绝不将沉默或顺从视为架构扩权。",
                    "可验证契约 SPEC-004：classify_disclosure 仅在 not_understood_prototype 分支自动挂起 KD 书签，由 tests/test_workbench.py 持续守门。",
                ],
                "open_horizons": [
                    "赫布激活扩散参数 beta=0.22 在大规模长周期图谱下的召回信噪比仍挂于 KD-001 观察。",
                ],
                "intent_refs": ["INT-001", "INT-002", "INT-005"],
                "spec_refs": ["SPEC-001", "SPEC-003", "SPEC-004"],
                "plan_refs": ["MT-001", "ST-001", "WP-001", "WP-002", "WP-006"],
                "resolved_kd_refs": ["KD-003"],
                "open_kd_refs": ["KD-001"],
                "eval_refs": ["EVAL-001", "EVAL-002"],
                "script_refs": ["web/SpectralCanvas.ts", "src/triage_gate.py", "src/workbench_api.py", "tests/test_workbench.py"],
                "thread_refs": ["THR-001", "THR-002"],
                "supersedes": [],
            },
            "# SYN-001 · 第一阶段志：零弹窗画布与诚实三态分拣\n\n"
            "## 1. 原初问题与语境 (Origin & Urstiftung)\n\n"
            "项目起点并非现成规格书，而是实验员面对传统 Agent 频繁弹窗与黑话堆砌时的双重不适：既渴望像拨动实体旋钮一样直接点选谱线，又拒绝在不理解底层机制时被迫签署虚假的“同意”。\n\n"
            "## 2. 认知转折与探针印证 (Sinnesgenesis & Pivotal Shifts)\n\n"
            "- **从心理旋转走向物理旋转**：通过并排检视 `direct-canvas.svg` 与 `modal-queue.svg`，瞬间暴露模态审批流对实验心流的割裂，同时也排除了剥夺知情权的静默跳过方案（`WP-003`）。\n"
            "- **用实测回执清偿算力疑虑**：针对端侧量化嵌入的内存顾虑（`KD-003`），以实测数据替代猜测并完成清偿。\n\n"
            "## 3. 固化结论与常驻规范 (Crystallized Knowledge)\n\n"
            "沉淀为 `SPEC-001`（零弹窗与显式授权不变量）、`SPEC-003`（单向无环编排标准）与 `SPEC-004`（三态分拣后置契约）。\n\n"
            "## 4. 知识债对账单与未决地平线 (Debt Reckoning & Open Horizons)\n\n"
            "- **已清偿知识债 (`resolved_kd_refs`):** `KD-003`\n"
            "- **仍开放边界 (`open_kd_refs`):** `KD-001`（待节点规模扩大后复核扩散衰减阈值）\n\n"
            "## 主体确证与签注 (Human Endorsement · 2026-11-25)\n\n"
            "- **Status:** `draft` → `endorsed`\n"
            "- **Owner Endorsement Note:** 第一阶段 ST-001 完结复盘确证：保留物理旋转选型脉络与 KD-001 开放边界。",
        ),
        (
            {
                "schema_version": SYNTHESIS_SCHEMA,
                "id": "SYN-002",
                "title": "专题认知结晶：跨会话谱峰标识 PK-### 存储演进与事件溯源未决边界",
                "kind": "topic_synthesis",
                "status": "draft",
                "trigger_mode": "user_directed",
                "user_prompt": "请总结跨会话谱峰标识 PK-### 存储演进与尚未闭合的事件溯源边界",
                "updated": "2026-11-25",
                "endorsed_date": None,
                "endorsement_note": None,
                "summary": "应用户指令专项汇总谱峰寻址规范（SPEC-002）与首期键值快照（WP-004）落地脉络，并明确多人并发事件溯源（WP-005 / KD-002）暂缓锁定的触发条件。",
                "origin_question": "如何在跨周复盘时让快捷键与 Agent 稳定共指同一谱峰，同时避免首期过度设计沉重的事件溯源架构？",
                "pivotal_shifts": [
                    "术语收束（SPEC-002 / THR-004）：终结 WaveItem、LineCursor 等同义混名，确立全栈唯一标准词 PeakHandle (PK-###)。",
                    "克制架构锁定（WP-004 vs WP-005）：首期以最小可逆字典快照满足单人跨会话寻址，将高迁移成本的追加式事件溯源挂入 KD-002。",
                ],
                "crystallized_conclusions": [
                    "所有前后端接口统一以 PeakHandle (PK-###) 寻址谱峰特征（SPEC-002）。",
                    "单人实验场景下 SpectralFeatureStore（WP-004）已通过实测回执覆盖。",
                ],
                "open_horizons": [
                    "当多人协作出现谱峰标注并发覆写冲突时（EVAL-003 风险提示），触发 KD-002 重审并决定是否启动 WP-005。",
                ],
                "intent_refs": ["INT-003"],
                "spec_refs": ["SPEC-002"],
                "plan_refs": ["ST-002", "WP-004", "WP-005"],
                "resolved_kd_refs": [],
                "open_kd_refs": ["KD-002"],
                "eval_refs": ["EVAL-003"],
                "script_refs": ["src/spectral_store.py"],
                "thread_refs": ["THR-003", "THR-004"],
                "supersedes": [],
            },
            "# SYN-002 · 专题认知结晶：PK-### 存储演进与事件溯源边界\n\n"
            "- **类型 (Kind):** `topic_synthesis` · **触发方式 (Trigger):** `user_directed` · **状态 (Status):** `draft`\n"
            "- **用户指定总结范围 (User Prompt):** “请总结跨会话谱峰标识 PK-### 存储演进与尚未闭合的事件溯源边界”\n\n"
            "## 1. 原初问题与语境 (Origin & Urstiftung)\n\n"
            "实验员希望下周重开同一光谱时仍能精确引用既有谱峰，但对是否一开始就引入 Event Sourcing 抱有审慎怀疑。\n\n"
            "## 2. 认知转折与探针印证 (Sinnesgenesis & Pivotal Shifts)\n\n"
            "- 统一领域语言为 `PeakHandle (PK-###)`（`SPEC-002`）。\n"
            "- 采纳可逆优先策略：先交付 `WP-004` 键值存储，将 `WP-005` 置于 `KD-002` 书签保护之下。\n\n"
            "## 3. 固化结论与常驻规范 (Crystallized Knowledge)\n\n"
            "- `SPEC-002` 标准词红线已生效；`src/spectral_store.py` 通过自动化回归校验。\n\n"
            "## 4. 知识债对账单与未决地平线 (Debt Reckoning & Open Horizons)\n\n"
            "- **已清偿知识债 (`resolved_kd_refs`):** 无\n"
            "- **仍开放边界 (`open_kd_refs`):** `KD-002`（待多人并发冲突场景出现时重审，目前本篇保持 `draft` 供责任人审阅签注）",
        ),
    ]
    for meta, body in syntheses:
        (syn_root / f"{meta['id']}.md").write_text(
            format_front_matter(meta, body), encoding="utf-8"
        )

    # 7. Execute deterministic formal verification receipt so initial state carries real SHA-256 hashes
    run_formal_verification(target)


def main() -> int:
    example_dir = SKILL_ROOT / "assets" / "four-graph-example"
    if example_dir.exists():
        import shutil
        shutil.rmtree(example_dir)
    seed_example(example_dir)
    print(f"Seeded four-graph example at {example_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
