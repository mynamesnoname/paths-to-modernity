"""
Result Grounding Guard Plugin for ToyAgent.

Catches numeric transcription errors and metric misattribution common in fast/small
LLMs (e.g., DeepSeek Flash miscopying `86.62%` as `86.26%`, or attributing
2WikiMultiHopQA's `97.43%` to MuSiQue).

Architecture (fits the unified 5-event LifecycleBus, zero third-party deps):
  1. PostToolUse : record high-signal numbers & surrounding lines from tool outputs
                   (`run_bash`, `read_file`, `ptm_*`) into a per-session EvidenceLedger.
  2. PreToolUse  : optionally gate Markdown/report writes (`write_file` / `edit_file`)
                   when high-confidence numeric copy errors or misattributions are found.
  3. Stop        : verify final assistant reply against the EvidenceLedger (+ optional
                   workspace data-file fallback), steering at most 1 retry on high-confidence
                   errors and emitting soft user notes for ungrounded/derived values.
"""

from __future__ import annotations

import math
import re
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from ..lifecycle import (
    HookDecision,
    LifecycleBus,
    PostToolContext,
    PreToolContext,
    StopContext,
    StopDecision,
)

DOC_EXTENSIONS = {".md", ".markdown", ".txt", ".mdx"}
DATA_FILE_EXTENSIONS = {".json", ".csv", ".tsv", ".log", ".md", ".txt", ".tex"}
IGNORED_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".cache", "archive"}

# Match high-signal numbers: decimals, percentages, scientific notation, comma-grouped integers, or >=3-digit integers
NUM_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_./-])"
    r"([+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?%?)"
    r"(?![A-Za-z0-9_])"
)

# Context patterns to skip as structural noise (list bullets, years, line refs, versions, dates)
LIST_BULLET_RE = re.compile(r"^\s*\d{1,2}[.)、]\s+")
LINE_REF_RE = re.compile(r"\bL\d+\b")
DATE_RE = re.compile(r"\b(?:19|20)\d{2}[-/.]\d{1,2}(?:[-/.]\d{1,2})?\b")
VERSION_RE = re.compile(r"\bv\d+(?:\.\d+)+\b", re.IGNORECASE)
NODE_ID_RE = re.compile(r"\b(?:INT|SPEC|LT|MT|ST|WP|KD|EVAL|SYN|THR)-\d+\b", re.IGNORECASE)
YEAR_RE = re.compile(r"^(?:19\d{2}|20\d{2})$")

# Label/entity tokens on a line (metric names, benchmark names, identifiers)
LABEL_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_@.-]{2,}|[\u4e00-\u9fff]{2,6}")
STOP_LABELS = {
    "the", "and", "for", "with", "from", "that", "this", "are", "was", "were",
    "pass", "fail", "error", "warning", "note", "line", "file", "total", "value",
    "result", "results", "score", "scores", "count", "time", "cost", "rate",
    "我们", "结果", "数据", "指标", "测试", "对比", "提升", "下降", "约为", "大约",
    "达到", "左右", "其中", "以及", "如下", "显示", "报告", "总结", "分析",
}


def _strip_code_and_urls(text: str) -> str:
    def _blank_keep_newlines(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")

    cleaned = re.sub(r"```[\s\S]*?```", _blank_keep_newlines, text)
    cleaned = re.sub(r"https?://\S+", " ", cleaned)
    cleaned = re.sub(r"file://\S+", " ", cleaned)
    return cleaned


def _normalize_number(raw: str) -> tuple[str, float, bool] | None:
    """Return (canonical_str, float_value, is_percent) or None if unparseable."""
    s = raw.strip().lstrip("+")
    is_pct = s.endswith("%")
    core = s[:-1] if is_pct else s
    core_no_comma = core.replace(",", "")
    try:
        val = float(core_no_comma)
    except ValueError:
        return None
    return core_no_comma, val, is_pct


def _is_high_signal_number(raw: str, line: str, start: int) -> bool:
    """Filter out list bullets, line refs, dates, years, versions, and small integers (< 100)."""
    norm = _normalize_number(raw)
    if norm is None:
        return False
    core, val, is_pct = norm

    # Skip list bullets at line start like "1. " or "2) "
    if start <= 4 and LIST_BULLET_RE.match(line):
        if raw.isdigit() and int(raw) <= 30:
            return False

    # Skip dates, versions, line refs, node IDs covering this span
    for pat in (DATE_RE, VERSION_RE, LINE_REF_RE, NODE_ID_RE):
        for m in pat.finditer(line):
            if m.start() <= start < m.end():
                return False

    # Skip bare 4-digit calendar years (1900..2099) without decimals or %
    if not is_pct and "." not in core and YEAR_RE.fullmatch(core):
        return False

    # Decimals, percentages, and scientific notation are always high-signal
    if "." in core or is_pct or "e" in core.lower():
        return True

    # Integers: keep >= 100 (or comma-formatted like 1,000) to avoid small-count noise
    return abs(val) >= 100


def _extract_labels(line: str) -> set[str]:
    """Extract informative entity/metric labels from a line for co-occurrence checks."""
    out: set[str] = set()
    for m in LABEL_TOKEN_RE.finditer(line):
        tok = m.group(0).lower().strip(".,;:")
        if len(tok) >= 3 and tok not in STOP_LABELS and not tok.isdigit():
            out.add(tok)
    return out


def _edit_distance_1_or_transposition(a: str, b: str) -> bool:
    """True if digit strings a and b differ by 1 substitution or 1 adjacent transposition."""
    da = re.sub(r"[^0-9]", "", a)
    db = re.sub(r"[^0-9]", "", b)
    if len(da) < 3 or len(da) != len(db) or da == db:
        return False
    diffs = [i for i, (ca, cb) in enumerate(zip(da, db)) if ca != cb]
    if len(diffs) == 1:
        return True
    if len(diffs) == 2:
        i, j = diffs
        return j == i + 1 and da[i] == db[j] and da[j] == db[i]
    return False


def _matches_with_rounding(claim_core: str, claim_val: float, claim_pct: bool, ev_core: str, ev_val: float, ev_pct: bool) -> bool:
    """Check exact match, percent<->decimal equivalence, or legitimate rounding (1-2 decimals)."""
    if claim_core == ev_core:
        return True

    # Normalize percent vs ratio (e.g., 86.62% <-> 0.8662)
    candidates = [ev_val]
    if claim_pct and not ev_pct and 0.0 < abs(ev_val) <= 1.0:
        candidates.append(ev_val * 100.0)
    elif not claim_pct and ev_pct:
        candidates.append(ev_val / 100.0)

    # Determine decimal precision of claimed number
    if "." in claim_core:
        decimals = len(claim_core.split(".", 1)[1])
        tol = 0.5 * (10 ** (-decimals)) + 1e-9
    else:
        # Integer claim: allow exact match or rounding of a decimal evidence value (e.g. 652.79 -> 653)
        tol = 0.500001 if "." in ev_core else 1e-9

    for target in candidates:
        if math.isclose(claim_val, target, abs_tol=tol, rel_tol=0.0):
            return True
    return False


@dataclass
class EvidenceEntry:
    raw: str
    core: str
    value: float
    is_percent: bool
    source: str
    line_no: int
    line_text: str
    labels: set[str] = field(default_factory=set)


@dataclass
class GroundingIssue:
    kind: str  # "LIKELY_COPY_ERROR" | "MISATTRIBUTED" | "UNGROUNDED"
    severity: str  # "hard" | "soft"
    claimed: str
    line: int
    snippet: str
    closest_evidence: str = ""
    evidence_source: str = ""
    detail: str = ""


class EvidenceLedger:
    """In-memory ledger of numeric facts observed in tool outputs and workspace files."""

    def __init__(self) -> None:
        self.entries: list[EvidenceEntry] = []
        self._by_core: dict[str, list[EvidenceEntry]] = {}
        self._known_labels: set[str] = set()

    def ingest_text(self, text: str, source: str) -> int:
        added = 0
        lines = text.splitlines()
        for idx, line in enumerate(lines, start=1):
            # Prefer exact same-line labels so adjacent table/bullet rows don't bleed into each other;
            # fall back to previous line only when the current line carries no labels (e.g., multiline JSON).
            labels = _extract_labels(line)
            if not labels and idx >= 2:
                labels = _extract_labels(lines[idx - 2])
            for m in NUM_TOKEN_RE.finditer(line):
                raw = m.group(1)
                if not _is_high_signal_number(raw, line, m.start()):
                    continue
                norm = _normalize_number(raw)
                if norm is None:
                    continue
                core, val, is_pct = norm
                entry = EvidenceEntry(
                    raw=raw,
                    core=core,
                    value=val,
                    is_percent=is_pct,
                    source=source,
                    line_no=idx,
                    line_text=line.strip()[:160],
                    labels=labels,
                )
                self.entries.append(entry)
                self._by_core.setdefault(core, []).append(entry)
                self._known_labels.update(labels)
                added += 1
        return added

    def ingest_workspace_files(self, workspace: Path, max_files: int = 80, max_bytes: int = 200_000) -> int:
        """Fallback scan of workspace data/result files when session ledger is empty or misses a fact."""
        total = 0
        scanned = 0
        ws = workspace.resolve()
        for p in sorted(ws.rglob("*")):
            if scanned >= max_files:
                break
            if not p.is_file() or p.suffix.lower() not in DATA_FILE_EXTENSIONS:
                continue
            rel = p.relative_to(ws)
            if any(part in IGNORED_DIRS or part.startswith(".") for part in rel.parts):
                continue
            try:
                if p.stat().st_size > max_bytes:
                    continue
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            total += self.ingest_text(text, source=str(rel))
            scanned += 1
        return total


def check_grounding(
    text: str,
    ledger: EvidenceLedger,
    workspace: Path | None = None,
) -> dict[str, Any]:
    """Verify high-signal numbers in `text` against `ledger` (with optional workspace fallback)."""
    t0 = time.perf_counter()
    cleaned = _strip_code_and_urls(text)
    lines = cleaned.splitlines()

    if not ledger.entries and workspace is not None:
        ledger.ingest_workspace_files(workspace)

    issues: list[GroundingIssue] = []
    checked_claims = 0
    grounded_claims = 0
    workspace_scanned = False

    for idx, line in enumerate(lines, start=1):
        line_labels = _extract_labels(line)
        # Only care about labels that actually appear in the evidence ledger (metric/benchmark names)
        anchor_labels = line_labels.intersection(ledger._known_labels)

        for m in NUM_TOKEN_RE.finditer(line):
            raw = m.group(1)
            if not _is_high_signal_number(raw, line, m.start()):
                continue
            norm = _normalize_number(raw)
            if norm is None:
                continue
            core, val, is_pct = norm
            checked_claims += 1

            # 1. Exact or rounding-tolerant match in ledger
            matched_entries = [
                e for e in ledger.entries
                if _matches_with_rounding(core, val, is_pct, e.core, e.value, e.is_percent)
            ]

            # Lazy workspace fallback if not in session tool outputs
            if not matched_entries and workspace is not None and not workspace_scanned:
                ledger.ingest_workspace_files(workspace)
                workspace_scanned = True
                anchor_labels = line_labels.intersection(ledger._known_labels)
                matched_entries = [
                    e for e in ledger.entries
                    if _matches_with_rounding(core, val, is_pct, e.core, e.value, e.is_percent)
                ]

            if matched_entries:
                # 2. Check for metric misattribution ("right number, wrong row/metric")
                if anchor_labels:
                    if len(anchor_labels) <= 3:
                        co_occurring = [e for e in matched_entries if anchor_labels.issubset(e.labels)]
                    else:
                        co_occurring = [e for e in matched_entries if e.labels.intersection(anchor_labels)]
                    if not co_occurring:
                        ev = matched_entries[0]
                        issues.append(
                            GroundingIssue(
                                kind="MISATTRIBUTED",
                                severity="hard",
                                claimed=raw,
                                line=idx,
                                snippet=line.strip()[:120],
                                closest_evidence=ev.line_text,
                                evidence_source=f"{ev.source}:{ev.line_no}",
                                detail=(
                                    f"Value `{raw}` exists in `{ev.source}:{ev.line_no}`, "
                                    f"but not alongside {sorted(anchor_labels)[:3]}"
                                ),
                            )
                        )
                        continue
                grounded_claims += 1
                continue

            # 3. Not found: check for high-confidence copy error (digit transposition / 1-digit typo)
            near_matches = [
                e for e in ledger.entries
                if _edit_distance_1_or_transposition(core, e.core)
                and (not anchor_labels or bool(e.labels.intersection(anchor_labels)))
            ]
            if near_matches:
                ev = near_matches[0]
                issues.append(
                    GroundingIssue(
                        kind="LIKELY_COPY_ERROR",
                        severity="hard",
                        claimed=raw,
                        line=idx,
                        snippet=line.strip()[:120],
                        closest_evidence=ev.line_text,
                        evidence_source=f"{ev.source}:{ev.line_no}",
                        detail=f"Claimed `{raw}` not found; closest source value is `{ev.raw}` at `{ev.source}:{ev.line_no}`",
                    )
                )
            else:
                issues.append(
                    GroundingIssue(
                        kind="UNGROUNDED",
                        severity="soft",
                        claimed=raw,
                        line=idx,
                        snippet=line.strip()[:120],
                        detail=f"Value `{raw}` not found verbatim in tool outputs or workspace files (may be derived/converted)",
                    )
                )

    hard_issues = [i for i in issues if i.severity == "hard"]
    soft_issues = [i for i in issues if i.severity == "soft"]
    verdict = "BLOCK" if hard_issues else ("WARN" if soft_issues else "PASS")

    return {
        "verdict": verdict,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2),
        "summary": {
            "checked_claims": checked_claims,
            "grounded_claims": grounded_claims,
            "hard_issues": len(hard_issues),
            "soft_issues": len(soft_issues),
        },
        "issues": [asdict(i) for i in issues],
    }


def _format_feedback(report: dict[str, Any]) -> str:
    lines = ["[Result Grounding Guard] Detected likely numeric/result transcription error(s):"]
    for issue in report["issues"]:
        if issue["severity"] == "hard":
            lines.append(
                f"- [{issue['kind']}] L{issue['line']} `{issue['claimed']}`: {issue['detail']} "
                f"| source: `{issue['closest_evidence']}`"
            )
    lines.append("Please verify against the quoted source line(s) and correct the numbers before finalizing.")
    return "\n".join(lines)


def install_result_grounding_plugin(
    bus: LifecycleBus,
    gate_doc_writes: bool = True,
    workspace_fallback: bool = True,
) -> dict[str, EvidenceLedger]:
    """Attach Result Grounding Guard hooks to a ToyAgent LifecycleBus."""
    ledgers: dict[str, EvidenceLedger] = {}

    def _ledger(session_id: str) -> EvidenceLedger:
        return ledgers.setdefault(session_id, EvidenceLedger())

    def on_post_tool_use(ctx: PostToolContext) -> None:
        if ctx.error or not ctx.result:
            return
        if ctx.tool_name in {"run_bash", "read_file", "ptm_status", "ptm_verify", "ptm_build"}:
            src = str(ctx.tool_args.get("path") or ctx.tool_name)
            _ledger(ctx.session_id).ingest_text(ctx.result, source=src)

    def on_pre_tool_use(ctx: PreToolContext) -> HookDecision | None:
        if not gate_doc_writes or ctx.tool_name not in {"write_file", "edit_file"}:
            return None
        path = str(ctx.tool_args.get("path") or ctx.tool_args.get("Path") or "")
        if Path(path).suffix.lower() not in DOC_EXTENSIONS:
            return None
        key = "content" if "content" in ctx.tool_args else ("replacement" if "replacement" in ctx.tool_args else "")
        text = str(ctx.tool_args.get(key, "")) if key else ""
        if not text.strip():
            return None

        report = check_grounding(
            text,
            _ledger(ctx.session_id),
            workspace=ctx.workspace if workspace_fallback else None,
        )
        if report["verdict"] == "BLOCK":
            return HookDecision(decision="deny", reason=_format_feedback(report))
        return None

    def on_stop(ctx: StopContext) -> StopDecision | None:
        if ctx.continuation_active:
            return None
        report = check_grounding(
            ctx.assistant_output,
            _ledger(ctx.session_id),
            workspace=ctx.workspace if workspace_fallback else None,
        )
        if report["verdict"] == "BLOCK":
            return StopDecision(decision="continue", reason=_format_feedback(report))

        soft = [i["claimed"] for i in report["issues"] if i["severity"] == "soft"]
        if soft:
            return StopDecision(
                decision="stop",
                user_notes=[
                    f"[Grounding Note] Ungrounded number(s) (verify if derived): {', '.join(soft[:6])}"
                ],
            )
        return None

    bus.on_post_tool_use(on_post_tool_use)
    bus.on_pre_tool_use(on_pre_tool_use)
    bus.on_stop(on_stop)
    return ledgers
