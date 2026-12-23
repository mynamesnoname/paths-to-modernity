---
schema: lexical-glossary/v1
owner: user
max_phrase_words: 6
max_phrase_chars: 24
description: >
  Personal canonical terminology table (words & short phrases only; no sentences or paragraphs).
  Used by lexical_guard.py for upstream prompt injection and deterministic post-generation verification.
---

# Personal Lexical Glossary

> 约束：仅收录 **词或短语**（`canonical` 与 `avoid` 均不得超过 6 个英文词或 24 个字符，不收录整句/段落）。

| canonical | avoid | domain | mode | note |
| :--- | :--- | :--- | :--- | :--- |
| scatter | 散布, 弥散, 散射分布 | astrophysics, statistics | hard | 统计学/天体物理语境保持英文 |
| halo | 暗物质晕, 暗晕, 晕结构 | astrophysics | hard | 暗物质晕直接写 halo |
| redshift | 红移量 | astrophysics | soft | 通用可接受“红移”，但避免冗长译法 |
| 缔造现代 | 走向现代之路, 通往现代之路, 现代性之路 | ptm | hard | Paths to Modernity 固定中译 |
| Knowledge Debt | 知识债, 认知欠债 | ptm | hard | 保持英文或缩写 KD |
| grounding | 接地, 锚定落地 | philosophy, ai | soft | 避免生硬直译“接地” |
| epistemic | 认识论的, 认知论层面 | philosophy, ptm | soft | 可写 epistemic 或“认识论” |
| affordance | 供能性, 可供性, 示能 | hci, philosophy | hard | 保持英文 affordance |
| harness | 线束, 挽具, 马具 | ai-engineering | hard | Agent harness 保持英文 |
| token | 词元, 令牌 | ai-engineering | hard | LLM 语境保持英文 token |
