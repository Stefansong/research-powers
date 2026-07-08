---
name: academic-search
description: Use when searching literature, verifying citations, or fetching paper metadata across sources. Triggers on "检索文献"、"查论文"、"verify reference"、"这篇文献存在吗"、"DOI"、"PMID"、"arXiv"、"引用验证"、"文献真实性".
---

# Academic Search

## Overview

对接 research-search MCP 的多源文献检索工具——覆盖 PubMed、arXiv、CrossRef、Semantic Scholar 四个数据源，提供统一检索、批量元数据获取、引用真实性验证和相关文献发现能力。核心的引用真实性验证工作流（防幻觉）是本 skill 最有价值的部分，逐条执行，不允许跳过。作为底层工具 skill 被 `literature-synthesis`、`pre-submission-verification`（Gate 3）、`manuscript-writing`、`citation-export` 等上层 skill 调用，也可独立使用。

## When to Use

- 跨 PubMed/arXiv/CrossRef/Semantic Scholar 构建并执行检索式
- 批量获取文献元数据（作者、摘要、DOI、期刊/会议、年份）
- 验证引用文献的真实性（anti-hallucination）——含仅有作者+年份+期刊、无 ID 的不完整引用反查
- 从已知文献出发发现相关研究（滚雪球）
- 了解某主题跨源的发表趋势（用 `per_source_totals` 统计）

## When NOT to Use

- 需要完整的系统性文献综述流程（PRISMA 筛选 + 证据评价）→ `literature-synthesis`（调用本 skill 作为子步骤）
- 纯粹的全文精读/翻译解读 → 属于 nature-reader 一类的工具，不在本插件范围内
- 只需要把已验证的引用导出为 EndNote/Zotero/BibTeX 文件 → `citation-export`
- 需要的数据库不在四源覆盖范围内（如 IEEE Xplore、ACM DL、Cochrane、CNKI）→ 用 `WebSearch` 补充检索

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`manifest.yaml`（`literature_sources` 决定默认 sources）

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/manifest.yaml`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

若环境已连 claude.ai PubMed MCP（`mcp__claude_ai_PubMed__*`）且激活域含 medical，医学检索可优先用它（结果含 MeSH、更全）；否则统一走 research-search 内置的 PubMed 源。

## MCP Tool Reference

本 skill 封装 research-search MCP（Task 24 实现）的以下 5 个工具——工具名/签名/返回结构是本插件的唯一权威定义，`citation-export`、`pre-submission-verification` 等下游 skill 与本表严格一致：

| 工具 | 签名 | 返回 |
|---|---|---|
| `search_papers` | `(query: str, sources?: list[str], year_from?: int, year_to?: int, limit?: int=20)` | `{results: [{id, source, title, authors, year, venue, doi, abstract}], per_source_totals}` |
| `get_metadata` | `(ids: list[str])` | `{articles: [...同上字段...]}` |
| `verify_citation` | `(citation_text: str)` | `{verified: bool, match?: {...}, candidates: [...], reason: str}` |
| `find_related` | `(id: str, limit?: int=10)` | `{seed: {...}, related: [...]}` |
| `export_citations` | `(ids: list[str], format: str)` — format∈{ris,bibtex,enw} | `{format, content: str, count: int}` |

本 skill 的 Workflow 使用前 4 个工具（`search_papers`/`get_metadata`/`verify_citation`/`find_related`）；`export_citations` 由 `citation-export` skill 调用，此处仅登记签名供两个 skill 保持一致。

## Workflow

### 1. 多源检索（Multi-Source Search）

```
sources = 激活领域包 manifest.yaml 的 literature_sources（用户显式指定 sources 时以用户为准）
→ search_papers(query="<关键词/检索式>", sources=sources, year_from=?, year_to=?, limit=20)
→ 返回 {results: [...], per_source_totals}
```

**合并去重（DOI 优先）：** 按 `id`（PMID/DOI/arXiv ID 三选一）去重；同一篇文献被多源命中时优先保留含 DOI 的记录，缺失字段互补，来源标注为命中的全部源（如 `source: pubmed+crossref`）。

**各源查询语法差异**（`search_papers` 内部按 source 适配，用户侧仍用自然语言/关键词即可）：
- `pubmed`：支持 MeSH（如构建 `"[MeSH Terms]"` 检索式）
- `arxiv`：用 `cat:` 分类前缀（如 `cat:cs.CV`）
- `crossref`：用 `query.bibliographic` 全文域
- `semanticscholar`：普通关键词/短语检索

⚠️ 多义词（如 "vision"、"model"、"learning"）用引号短语检索，避免自动展开导致大量无关结果。

**迭代：** 结果过多 → 收窄（加 `year_from`/`year_to`、精确短语）；过少 → 放宽（去限制词、增同义词）；离题 → 换关键词重试。

**输出：** 合并去重后的结果表 + 各源命中数（`per_source_totals`），可保存到 `search-strategy.md`（字段：检索式、sources、结果数）。

### 2. 元数据获取（Metadata Retrieval）

```
输入：PMID/DOI/arXiv ID 混合列表（可来自 search_papers 结果或用户提供）
→ get_metadata(ids=[...])
→ 返回 {articles: [{id, source, title, authors, year, venue, doi, abstract}, ...]}
```

统一解析——同一次调用可混合传入不同类型的 ID，无需用户预先分类；对每条结果提取标题/作者/期刊/年份/DOI/摘要用于筛选或格式化展示。

**批量限制：** 每次建议不超过 20 个 ID，超过则分批调用。

### 3. 引用验证（Citation Verification，防幻觉核心）

验证引用文献是否真实存在——**防止 AI 幻觉**。这是本 skill 最核心、最不可跳过的工作流，对每条待验证引用逐条执行：

```
对每条待验证引用:
  1. 如有 PMID/DOI/arXiv ID → get_metadata(ids=[ID])
     → 确认标题、作者、年份是否匹配
     → 如返回解析错误或该 ID 不存在 → 视同 ID 不存在，标记 ⚠️
  2. 如仅有作者+年份+期刊/会议（不完整引用，无 ID）→ verify_citation(citation_text="<原始引用文本>")
     → 按标题相似度分级判定：
        - 相似度 ≥ 0.85 → ✅ Verified
        - 相似度 0.6–0.85 → ⚠️ Suspicious（从 candidates 中取最可能匹配项，标注需人工核对）
        - 相似度 < 0.6 → ❌ Not Found（四源均未命中）
  3. 找到但信息不匹配（作者/年份/期刊不符）→ ❌ Mismatch（报告具体差异，如"年份应为 2021 而非 2022"）
  4. research-search MCP 工具报错（连接失败/参数异常）→ 标记 ⚠️ Not Found（不要误判为系统错误，也绝不伪造结果）
  5. **`verified=false` 的所有引用必须标红并要求作者逐一核对**——不允许因为"大概率是真的"而放行
```

**输出：** Citation Verification Report（模板见 `${CLAUDE_PLUGIN_ROOT}/skills/academic-search/references/output-templates.md`，含 ✅/⚠️/❌ 状态示例）。

### 4. 相关文献（Related Literature / Snowball）

```
输入：1-5 篇核心文献的 ID（PMID/DOI/arXiv ID）
→ 对每篇：find_related(id=ID, limit=10)
→ 返回 {seed: {...}, related: [...]}（S2 引用网络）
→ 合并结果并去重（基于 id）
→ get_metadata 补全元数据
→ 按相关性排序，推荐 Top N，用于补充文献综述的 gap
```

## Output

| 工作流 | 输出 |
|------|------|
| 1. 多源检索 | 合并去重结果表 + 各源命中数，可存 `search-strategy.md` |
| 2. 元数据获取 | 格式化的文献元数据（表格） |
| 3. 引用验证 | Citation Verification Report（`${CLAUDE_PLUGIN_ROOT}/skills/academic-search/references/output-templates.md`） |
| 4. 相关文献 | 去重后的滚雪球结果 + Top N 推荐 |

**溯源与引用属性规则（所有工作流通用）：**
- 每条结果/每条引用呈现时必须标注来源数据库（`source: pubmed` / `arxiv` / `crossref` / `semanticscholar`，多源命中则列出全部）
- 有 DOI 的必须附 DOI 链接（`https://doi.org/<DOI>`）
- **来自 PubMed 源的结果额外要求 "According to PubMed" 式的溯源声明 + DOI 链接**（沿用上游 PubMed MCP 的合规要求，其余源不做此额外要求）

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "搜到 0 结果说明没有相关文献" | 可能是检索式太窄——放宽限定词或换同义词，必要时扩大 `sources` |
| "一个源就有所有文献" | 没有单一数据源覆盖所有学科——医学补 pubmed，AI/CS 补 arxiv，跨学科用 crossref/semanticscholar 补充 |
| "随便挑一个 ID 交上去" | ID 错误会导致引用完全错误——必须经工作流 3（`verify_citation`/`get_metadata`）验证 |
| "全文都能拿到" | research-search MCP 内置源只提供元数据级信息，不含全文抓取；医学域可用已连接的 claude.ai PubMed MCP 取 PMC 全文，否则标记 "full text unavailable" |
| "我记得这篇文献说了..." | 必须用 `get_metadata`/`verify_citation` 验证，AI 记忆不可靠 |
| "一次检索就够了" | 用 `find_related` 滚雪球 + 迭代检索式（收窄/放宽/换词） |

## Convergence

根据工作流不同：
- 工作流 1：检索式确定 + 结果数量合理 + 已去重 + 各源命中数已记录
- 工作流 2：所有 ID 的元数据已获取并格式化
- 工作流 3：所有引用已标记验证状态（✅/⚠️/❌）且 `verified=false` 条目已提醒作者核对
- 工作流 4：滚雪球结果已去重并推荐 Top N

## Red Flags — STOP

- **禁止编造 ID（PMID/DOI/arXiv ID）**——必须从 `search_papers` 或 `verify_citation` 获取
- **禁止引用未验证的文献**——每条引用必须通过工作流 3 验证
- **不确定文献是否存在 → 明确告知用户**，不要猜测
- **research-search MCP 返回错误时 → 说明连接问题，不要伪造结果**
- **禁止省略来源标注和 DOI 链接**（见 Output 溯源规则）——尤其 PubMed 源结果缺失溯源声明视为不合规

## 衔接规则

本 skill 是底层工具 skill，主要被上层调用，也可独立运行。

### 强制衔接（不可跳过）
- 验证引用真实性时 → **必须**走工作流 3，禁止凭记忆判断文献是否存在
- 每条结果/引用呈现 → **必须**带来源数据库标注（PubMed 源额外带 DOI 链接 + 溯源声明）

### 前置依赖
- 无——可独立运行；被上层 skill 调用时按下表选择工作流：

| 调用 skill | 使用工作流 | 场景 |
|-----------|----------|------|
| `literature-synthesis` | 1, 2, 4 | 完整检索流程（多源检索 + 批量元数据 + 滚雪球） |
| `pre-submission-verification` | 3 | Gate 3 Phase A 引用真实性验证 |
| `citation-export` | 3（前置） | 导出前先验证，绝不导出未验证条目 |
| `manuscript-writing` | 2 | 撰写 References 时获取元数据 |

### 可选衔接
- 用户直接说"帮我查文献"、"这篇文献存在吗"、"帮我找相关文献" → 独立执行对应工作流
- 工作流 1 输出的 `search-strategy.md` → 可供 `literature-synthesis` 复用
