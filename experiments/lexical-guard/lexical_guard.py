#!/usr/bin/env python3
"""
Lexical Guard Prototype:
1. Deterministic Glossary Verification (Problem 1: canonical vs. avoid terms, words/phrases only)
2. Curated-Corpus Unfamiliar / Coined Term Detection (Problem 2: surprisal against user corpus)
3. Compact Upstream Prompt Injection formatter

Zero third-party dependencies required (uses jieba automatically if installed).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

try:
    import jieba  # type: ignore

    HAS_JIEBA = True
except ImportError:
    HAS_JIEBA = False

# ---------------------------------------------------------------------------
# Built-in lightweight common-word exemption lists (avoid false positives)
# ---------------------------------------------------------------------------

COMMON_EN_WORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "can", "will", "would", "should", "could",
    "may", "might", "must", "use", "used", "using", "user", "users", "data",
    "code", "file", "files", "text", "line", "lines", "list", "word", "words",
    "term", "terms", "mode", "type", "name", "path", "json", "yaml", "html",
    "markdown", "python", "script", "scripts", "tool", "tools", "hook", "hooks",
    "agent", "agents", "model", "models", "prompt", "output", "input", "check",
    "plan", "spec", "note", "notes", "rule", "rules", "step", "steps", "turn",
    "turns", "chat", "true", "false", "none", "null", "soft", "hard", "pass",
    "warn", "block", "info", "error", "diff", "stop", "allow", "deny", "test",
    "tests", "time", "more", "most", "some", "many", "much", "very", "just",
    "only", "also", "then", "than", "when", "what", "which", "where", "while",
    "into", "onto", "over", "under", "about", "after", "before", "between",
    "through", "without", "within", "each", "both", "such", "same", "other",
    "first", "second", "third", "last", "next", "new", "old", "good", "bad",
    "high", "low", "long", "short", "large", "small", "make", "made", "take",
    "give", "given", "show", "need", "needs", "work", "works", "run", "running",
    "build", "built", "read", "write", "edit", "keep", "find", "found", "part",
    "case", "cases", "point", "level", "value", "score", "count", "index",
    "state", "scope", "graph", "node", "nodes", "edge", "edges", "view", "views",
    "local", "global", "system", "simple", "direct", "clear", "clean", "exact",
    "draft", "final", "valid", "based", "using", "result", "results", "report",
    "reason", "option", "config", "format", "status", "action", "target",
    "source", "change", "update", "create", "delete", "remove", "return",
    "check", "verify", "review", "design", "method", "module", "engine",
    "server", "client", "window", "memory", "corpus", "domain", "phrase",
    "length", "number", "string", "object", "record", "review", "intent",
    "because", "however", "instead", "already", "always", "never", "often",
    "still", "again", "every", "single", "double", "second", "example",
    "version", "default", "current", "general", "specific", "common", "custom",
    "support", "context", "content", "message", "process", "project", "session",
    "summary", "problem", "solution", "question", "answer", "analysis",
    "llm", "api", "cli", "cpu", "gpu", "svg", "css", "url", "mcp", "ptm",
    "lora", "bpe", "utf", "ascii", "regex", "sqlite", "github", "macos",
}

COMMON_ZH_WORDS = {
    "我们", "你们", "他们", "这个", "那个", "这些", "那些", "一个", "一种", "一些",
    "可以", "可能", "应该", "需要", "必须", "能够", "已经", "正在", "通过", "使用",
    "进行", "实现", "处理", "检查", "验证", "输出", "输入", "内容", "文本", "结果",
    "问题", "方法", "方案", "设计", "系统", "模型", "工具", "文件", "代码", "数据",
    "用户", "对话", "回复", "记录", "规则", "机制", "结构", "方式", "过程", "状态",
    "情况", "场景", "阶段", "部分", "方面", "原因", "效果", "影响", "变化", "成本",
    "时间", "空间", "范围", "目标", "任务", "步骤", "条件", "标准", "原则", "约束",
    "概念", "术语", "名词", "短语", "词语", "表达", "语义", "语境", "领域", "语料",
    "文档", "报告", "图表", "页面", "版本", "配置", "参数", "脚本", "插件", "原型",
    "测试", "运行", "构建", "更新", "修改", "替换", "删除", "新增", "保留", "生成",
    "如果", "因为", "所以", "但是", "而且", "或者", "以及", "同时", "因此", "不过",
    "然后", "之后", "之前", "其中", "包括", "例如", "比如", "也就是说", "换句话说",
    "实际上", "本质上", "基本上", "一般来说", "通常", "直接", "自动", "手动", "局部",
    "全局", "确定性", "可读性", "准确性", "可靠性", "一致性", "兼容性", "复杂度",
    "上下文", "工作流", "知识库", "词频表", "名词表", "语料库", "误报率", "命中率",
    "第一", "第二", "第三", "主要", "核心", "关键", "重要", "常见", "特殊", "具体",
    "简单", "复杂", "完整", "局部", "轻量", "快速", "高效", "稳定", "安全", "明确",
    "非常", "比较", "相对", "完全", "绝对", "尽量", "避免", "防止", "保证", "确保",
    "提供", "支持", "允许", "禁止", "触发", "拦截", "放行", "提示", "警告", "报错",
    "理解", "判断", "分析", "评估", "比较", "选择", "决定", "确认", "审核", "通过",
}

# Suffixes that frequently appear in LLM-coined Chinese jargon / buzzwords
ZH_JARGON_SUFFIXES = (
    "范式", "矩阵", "闭环", "底座", "赋能", "链路", "抓手", "颗粒度",
    "势能", "心智", "生态位", "方法论", "本体论", "认识论", "现象学",
    "形态", "层级", "维度", "机制", "体系", "架构", "逻辑", "耦合",
    "对齐", "坍缩", "涌现", "异化", "表征", "建构", "解构", "重构",
    "泛化", "具身", "超验", "先验", "后验", "内化", "外化", "量化",
    "化", "性", "态", "度",
)

SENTENCE_PUNCT_RE = re.compile(r"[。！？!?；;\n]")


@dataclass
class GlossaryEntry:
    canonical: str
    avoid: list[str]
    domains: list[str]
    mode: str  # "hard" | "soft"
    note: str


@dataclass
class GlossaryViolation:
    avoid: str
    canonical: str
    mode: str
    domains: list[str]
    line: int
    snippet: str
    note: str


@dataclass
class UnfamiliarTerm:
    term: str
    kind: str  # "en_technical" | "zh_emphasized" | "zh_jargon" | "zh_rare"
    corpus_count: int
    corpus_doc_freq: int
    explained: bool
    severity: str  # "warn" | "info"
    line: int
    snippet: str


# ---------------------------------------------------------------------------
# 1. Glossary Parser (with strict word/phrase-only validation)
# ---------------------------------------------------------------------------

def _validate_phrase(text: str, max_words: int = 6, max_chars: int = 24) -> str | None:
    s = text.strip()
    if not s:
        return "empty phrase"
    if SENTENCE_PUNCT_RE.search(s):
        return f"contains sentence punctuation: {s!r}"
    if len(s) > max_chars:
        return f"exceeds {max_chars} chars ({len(s)}): {s!r}"
    en_words = re.findall(r"[A-Za-z0-9_-]+", s)
    if len(en_words) > max_words:
        return f"exceeds {max_words} words ({len(en_words)}): {s!r}"
    return None


def parse_glossary(path: Path) -> tuple[list[GlossaryEntry], list[str]]:
    """Parse Markdown table glossary and enforce word/phrase-only constraint."""
    raw = path.read_text(encoding="utf-8")
    entries: list[GlossaryEntry] = []
    schema_errors: list[str] = []

    in_table = False
    headers: list[str] = []
    for lineno, line in enumerate(raw.splitlines(), start=1):
        stripped = line.strip()
        if not stripped.startswith("|"):
            in_table = False
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if not in_table:
            headers = [h.lower() for h in cells]
            in_table = True
            continue
        # Skip separator row like | :--- | :--- |
        if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
            continue
        if len(cells) < 2:
            continue

        row = {headers[i]: cells[i] if i < len(cells) else "" for i in range(len(headers))}
        canonical = row.get("canonical", "").strip("` ")
        avoid_raw = row.get("avoid", "")
        domains_raw = row.get("domain", "") or row.get("domains", "")
        mode = (row.get("mode", "hard") or "hard").strip().lower()
        note = row.get("note", "").strip()

        err = _validate_phrase(canonical)
        if err:
            schema_errors.append(f"Line {lineno} canonical invalid: {err}")
            continue

        avoid_list = [a.strip("` ") for a in re.split(r"[,，/|]+", avoid_raw) if a.strip()]
        valid_avoids: list[str] = []
        for a in avoid_list:
            a_err = _validate_phrase(a)
            if a_err:
                schema_errors.append(f"Line {lineno} avoid invalid: {a_err}")
            else:
                valid_avoids.append(a)

        domains = [d.strip().lower() for d in re.split(r"[,，\s]+", domains_raw) if d.strip()]
        if mode not in {"hard", "soft"}:
            mode = "hard"

        if valid_avoids:
            entries.append(
                GlossaryEntry(
                    canonical=canonical,
                    avoid=valid_avoids,
                    domains=domains,
                    mode=mode,
                    note=note,
                )
            )
    return entries, schema_errors


# ---------------------------------------------------------------------------
# 2. Text Sanitization & Tokenization (Markdown-aware)
# ---------------------------------------------------------------------------

def strip_markdown_code_and_urls(text: str) -> str:
    """Replace fenced code blocks, inline code, HTML tags, and URLs with spaces,
    preserving line numbers so diagnostics point to exact lines."""
    # Preserve newlines inside fenced blocks
    def _blank_keep_newlines(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")

    cleaned = re.sub(r"^---[\s\S]*?---\n", _blank_keep_newlines, text, count=1)
    cleaned = re.sub(r"```[\s\S]*?```", _blank_keep_newlines, cleaned)
    cleaned = re.sub(r"`[^`\n]+`", " ", cleaned)
    cleaned = re.sub(r"https?://\S+", " ", cleaned)
    cleaned = re.sub(r"file://\S+", " ", cleaned)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return cleaned


def extract_en_terms(text: str) -> list[str]:
    # Capture English words and hyphenated compounds (e.g., sub-halo, meta-cognitive)
    raw = re.findall(r"\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*\b", text)
    return [w.lower() for w in raw if len(w) >= 3]


def extract_zh_ngrams(text: str, min_n: int = 2, max_n: int = 6) -> list[str]:
    """Extract Chinese n-grams from contiguous CJK spans (or jieba tokens if available)."""
    terms: list[str] = []
    spans = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    if HAS_JIEBA:
        for span in spans:
            for tok in jieba.cut(span):
                if len(tok) >= 2:
                    terms.append(tok)
        return terms

    for span in spans:
        L = len(span)
        for n in range(min_n, min(max_n, L) + 1):
            for i in range(L - n + 1):
                terms.append(span[i : i + n])
    return terms


def build_corpus_index(
    corpus_paths: list[Path],
    output_path: Path,
    extensions: tuple[str, ...] = (".md", ".txt"),
) -> dict[str, Any]:
    """Scan curated Markdown/text files and build a compact familiarity frequency index."""
    t0 = time.perf_counter()
    en_tf: Counter[str] = Counter()
    en_df: Counter[str] = Counter()
    zh_tf: Counter[str] = Counter()
    zh_df: Counter[str] = Counter()

    files_indexed: list[str] = []
    for root in corpus_paths:
        resolved_root = root.resolve()
        if resolved_root.is_file():
            candidates = [resolved_root]
        elif resolved_root.is_dir():
            candidates = sorted(
                p for p in resolved_root.rglob("*")
                if p.is_file()
                and p.suffix.lower() in extensions
                and not any(part.startswith(".") for part in p.relative_to(resolved_root).parts)
            )
        else:
            continue

        for fpath in candidates:
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            cleaned = strip_markdown_code_and_urls(content)
            en_tokens = extract_en_terms(cleaned)
            zh_tokens = extract_zh_ngrams(cleaned, min_n=2, max_n=6)

            en_tf.update(en_tokens)
            en_df.update(set(en_tokens))
            zh_tf.update(zh_tokens)
            zh_df.update(set(zh_tokens))
            files_indexed.append(str(fpath))

    # Keep index compact: all English terms (tf >= 1), Chinese terms with tf >= 1
    # (for larger corpora, pruning very long rare n-grams keeps file tiny)
    zh_compact = {
        k: [int(v), int(zh_df[k])]
        for k, v in zh_tf.items()
        if len(k) <= 4 or v >= 2
    }
    en_compact = {k: [int(v), int(en_df[k])] for k, v in en_tf.items()}

    index = {
        "schema": "lexical-corpus-index/v1",
        "tokenizer": "jieba" if HAS_JIEBA else "stdlib-ngram",
        "doc_count": len(files_indexed),
        "total_en_tokens": sum(en_tf.values()),
        "total_zh_ngrams": sum(zh_tf.values()),
        "build_ms": round((time.perf_counter() - t0) * 1000, 1),
        "sources": [str(p) for p in corpus_paths],
        "en": en_compact,
        "zh": zh_compact,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    return index


# ---------------------------------------------------------------------------
# 3. Formal Verification + Unfamiliar / Coined Term Detection
# ---------------------------------------------------------------------------

def _is_explained_nearby(line: str, term: str) -> bool:
    """Check if the term is immediately followed by a parenthetical gloss or definition."""
    esc = re.escape(term)
    # e.g., term（...） or term (...) or term：即...
    pattern = rf"{esc}\s*(?:[（(][^）)\n]{{2,60}}[）)]|[：:]\s*(?:即|指|也就是|表示|意为))"
    return bool(re.search(pattern, line, flags=re.IGNORECASE))


def _snippet(line: str, pos: int, width: int = 28) -> str:
    start = max(0, pos - width)
    end = min(len(line), pos + width)
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(line) else ""
    return f"{prefix}{line[start:end].strip()}{suffix}"


def check_text(
    text: str,
    glossary: list[GlossaryEntry],
    corpus_index: dict[str, Any] | None = None,
    domains: set[str] | None = None,
    max_unfamiliar_report: int = 12,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    cleaned = strip_markdown_code_and_urls(text)
    lines = cleaned.splitlines()

    # Build known canonical set so canonical glossary terms are never flagged as unfamiliar
    known_canonical_lower = {e.canonical.lower() for e in glossary}
    known_canonical_exact = {e.canonical for e in glossary}

    # --- Problem 1: Deterministic Glossary Check ---
    violations: list[GlossaryViolation] = []
    active_entries = [
        e for e in glossary
        if not domains or not e.domains or bool(domains.intersection(e.domains))
    ]

    for entry in active_entries:
        for avoid in entry.avoid:
            is_ascii = all(ord(ch) < 128 for ch in avoid)
            if is_ascii:
                pat = re.compile(rf"\b{re.escape(avoid)}\b", flags=re.IGNORECASE)
            else:
                pat = re.compile(re.escape(avoid))

            for idx, line in enumerate(lines, start=1):
                for m in pat.finditer(line):
                    violations.append(
                        GlossaryViolation(
                            avoid=avoid,
                            canonical=entry.canonical,
                            mode=entry.mode,
                            domains=entry.domains,
                            line=idx,
                            snippet=_snippet(line, m.start()),
                            note=entry.note,
                        )
                    )

    # --- Problem 2: Unfamiliar / Coined Term Detection ---
    unfamiliar: list[UnfamiliarTerm] = []
    seen_terms: set[str] = set()
    en_index: dict[str, list[int]] = (corpus_index or {}).get("en", {})
    zh_index: dict[str, list[int]] = (corpus_index or {}).get("zh", {})
    has_corpus = bool(corpus_index and corpus_index.get("doc_count", 0) > 0)

    if has_corpus:
        # 2a. Quoted or bolded Chinese candidate terms (LLMs frequently wrap coined terms in “...” / 「...」 / **...**)
        zh_emph_re = re.compile(r"(?:[“「『]|\*\*)([\u4e00-\u9fff]{2,8})(?:[”」』]|\*\*)")
        # 2b. Chinese jargon-suffix compounds (3-6 CJK chars ending in typical jargon/buzzword suffixes)
        suffix_alt = "|".join(sorted((re.escape(s) for s in ZH_JARGON_SUFFIXES), key=len, reverse=True))
        zh_jargon_re = re.compile(rf"([\u4e00-\u9fff]{{1,4}}(?:{suffix_alt}))")
        # 2c. English technical/coined words (hyphenated compounds OR long >= 8 char words)
        en_cand_re = re.compile(r"\b([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+|[A-Za-z]{8,})\b")

        for idx, line in enumerate(lines, start=1):
            # Quoted/bolded Chinese terms
            for m in zh_emph_re.finditer(line):
                term = m.group(1)
                if term in seen_terms or term in COMMON_ZH_WORDS or term in known_canonical_exact:
                    continue
                tf, df = zh_index.get(term, [0, 0])
                if tf == 0:
                    seen_terms.add(term)
                    explained = _is_explained_nearby(line, term)
                    unfamiliar.append(
                        UnfamiliarTerm(
                            term=term,
                            kind="zh_emphasized",
                            corpus_count=tf,
                            corpus_doc_freq=df,
                            explained=explained,
                            severity="info" if explained else "warn",
                            line=idx,
                            snippet=_snippet(line, m.start()),
                        )
                    )

            # Chinese jargon/coined compounds
            for m in zh_jargon_re.finditer(line):
                term = m.group(1)
                if len(term) < 3 or term in seen_terms or term in COMMON_ZH_WORDS or term in known_canonical_exact:
                    continue
                # Skip sub-spans already covered by a longer emphasized/jargon term
                if any(term in prev for prev in seen_terms if len(prev) > len(term)):
                    continue
                # Skip if any common 2-char function word starts the match (reduces false boundary hits)
                if term[:2] in {"可以", "需要", "进行", "通过", "使用", "一个", "这种", "这个", "已经", "如果", "因为", "但是", "为了", "以及", "能够", "没有", "不是"}:
                    continue
                tf, df = zh_index.get(term, [0, 0])
                if tf == 0:
                    seen_terms.add(term)
                    explained = _is_explained_nearby(line, term)
                    unfamiliar.append(
                        UnfamiliarTerm(
                            term=term,
                            kind="zh_jargon",
                            corpus_count=tf,
                            corpus_doc_freq=df,
                            explained=explained,
                            severity="info" if explained else "warn",
                            line=idx,
                            snippet=_snippet(line, m.start()),
                        )
                    )

            # English technical/coined words
            for m in en_cand_re.finditer(line):
                raw_term = m.group(1)
                low = raw_term.lower()
                if low in seen_terms or low in COMMON_EN_WORDS or low in known_canonical_lower:
                    continue
                tf, df = en_index.get(low, [0, 0])
                if tf == 0:
                    seen_terms.add(low)
                    explained = _is_explained_nearby(line, raw_term)
                    unfamiliar.append(
                        UnfamiliarTerm(
                            term=raw_term,
                            kind="en_technical",
                            corpus_count=tf,
                            corpus_doc_freq=df,
                            explained=explained,
                            severity="info" if explained else "warn",
                            line=idx,
                            snippet=_snippet(line, m.start()),
                        )
                    )

    # Sort warnings before info, keep top N
    unfamiliar.sort(key=lambda u: (0 if u.severity == "warn" else 1, u.line))
    unexplained_warns = [u for u in unfamiliar if u.severity == "warn"]

    # Compute text length (CJK chars + English words) for density gating
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", cleaned))
    en_words = len(re.findall(r"\b[A-Za-z]+\b", cleaned))
    effective_units = max(1, zh_chars + en_words * 2)
    unfamiliar_per_100 = round(len(unexplained_warns) / effective_units * 100, 2)

    hard_violations = [v for v in violations if v.mode == "hard"]
    soft_violations = [v for v in violations if v.mode == "soft"]

    if hard_violations:
        verdict = "BLOCK"
    elif len(unexplained_warns) >= 5 and unfamiliar_per_100 >= 2.0:
        verdict = "BLOCK"
    elif soft_violations or unexplained_warns:
        verdict = "WARN"
    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2),
        "text_units": effective_units,
        "summary": {
            "hard_glossary_violations": len(hard_violations),
            "soft_glossary_violations": len(soft_violations),
            "unexplained_unfamiliar_terms": len(unexplained_warns),
            "explained_new_terms": len(unfamiliar) - len(unexplained_warns),
            "unfamiliar_per_100_units": unfamiliar_per_100,
        },
        "glossary_violations": [asdict(v) for v in violations],
        "unfamiliar_terms": [asdict(u) for u in unfamiliar[:max_unfamiliar_report]],
    }


def apply_hard_autofix(text: str, glossary: list[GlossaryEntry], domains: set[str] | None = None) -> tuple[str, list[str]]:
    """Deterministically replace unambiguous hard-mode avoid terms outside code blocks."""
    # Split by fenced code blocks so we never touch code
    parts = re.split(r"(```[\s\S]*?```|`[^`\n]+`)", text)
    changes: list[str] = []
    active_entries = [
        e for e in glossary
        if e.mode == "hard" and (not domains or not e.domains or bool(domains.intersection(e.domains)))
    ]

    for i in range(0, len(parts), 2):  # even indices are non-code prose
        seg = parts[i]
        for entry in active_entries:
            for avoid in sorted(entry.avoid, key=len, reverse=True):
                is_ascii = all(ord(ch) < 128 for ch in avoid)
                pat = re.compile(rf"\b{re.escape(avoid)}\b", flags=re.IGNORECASE) if is_ascii else re.compile(re.escape(avoid))
                seg, n = pat.subn(entry.canonical, seg)
                if n > 0:
                    changes.append(f"{avoid} -> {entry.canonical} (x{n})")
        parts[i] = seg
    return "".join(parts), changes


def format_prompt_glossary(glossary: list[GlossaryEntry], domains: set[str] | None = None, max_entries: int = 20) -> str:
    active = [
        e for e in glossary
        if not domains or not e.domains or bool(domains.intersection(e.domains))
    ][:max_entries]
    if not active:
        return ""
    lines = ["[Lexical Glossary — prefer canonical terms, avoid left-hand translations]"]
    for e in active:
        tag = "MUST" if e.mode == "hard" else "PREFER"
        lines.append(f"- [{tag}] use `{e.canonical}` (avoid: {', '.join(e.avoid)})")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Lexical Guard CLI (Glossary + Corpus Familiarity)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("build-index", help="Build familiarity index from curated Markdown/text corpus")
    p_idx.add_argument("--corpus", nargs="+", required=True, help="Files or directories of curated corpus")
    p_idx.add_argument("--out", required=True, help="Output JSON index path")

    p_chk = sub.add_parser("check", help="Check a file or stdin text against glossary & corpus index")
    p_chk.add_argument("--glossary", required=True, help="Path to glossary.md")
    p_chk.add_argument("--index", help="Path to corpus_index.json (optional)")
    p_chk.add_argument("--file", help="Text/Markdown file to check (omit to read stdin)")
    p_chk.add_argument("--domains", help="Comma-separated active domains (optional)")
    p_chk.add_argument("--json", action="store_true", help="Emit machine-readable JSON")

    p_inj = sub.add_parser("prompt-snippet", help="Format compact glossary snippet for PreInvocation")
    p_inj.add_argument("--glossary", required=True)
    p_inj.add_argument("--domains", help="Comma-separated active domains (optional)")

    args = parser.parse_args()

    if args.cmd == "build-index":
        index = build_corpus_index([Path(p) for p in args.corpus], Path(args.out))
        print(json.dumps({
            "ok": True,
            "doc_count": index["doc_count"],
            "en_vocab": len(index["en"]),
            "zh_vocab": len(index["zh"]),
            "tokenizer": index["tokenizer"],
            "build_ms": index["build_ms"],
            "out": args.out,
        }, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "prompt-snippet":
        glossary, errs = parse_glossary(Path(args.glossary))
        if errs:
            print(f"Glossary warnings: {errs}", file=sys.stderr)
        doms = {d.strip().lower() for d in args.domains.split(",") if d.strip()} if args.domains else None
        print(format_prompt_glossary(glossary, domains=doms))
        return 0

    if args.cmd == "check":
        glossary, errs = parse_glossary(Path(args.glossary))
        index = json.loads(Path(args.index).read_text(encoding="utf-8")) if args.index and Path(args.index).exists() else None
        text = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
        doms = {d.strip().lower() for d in args.domains.split(",") if d.strip()} if args.domains else None
        report = check_text(text, glossary, index, domains=doms)
        if errs:
            report["glossary_schema_warnings"] = errs
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            s = report["summary"]
            print(f"[{report['verdict']}] ({report['elapsed_ms']} ms) | hard={s['hard_glossary_violations']} soft={s['soft_glossary_violations']} unfamiliar={s['unexplained_unfamiliar_terms']} (density={s['unfamiliar_per_100_units']}/100)")
            for v in report["glossary_violations"]:
                print(f"  - GLOSSARY ({v['mode'].upper()}) L{v['line']}: `{v['avoid']}` -> `{v['canonical']}` | {v['snippet']}")
            for u in report["unfamiliar_terms"]:
                tag = "EXPLAINED" if u["explained"] else "UNFAMILIAR"
                print(f"  - {tag} ({u['kind']}) L{u['line']}: `{u['term']}` (corpus={u['corpus_count']}) | {u['snippet']}")
        return 1 if report["verdict"] == "BLOCK" else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
