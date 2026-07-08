# Academic Search — Output Templates

Loaded on demand by academic-search. Keep the four-workflow structure (reasoning) in
SKILL.md; this file holds the static report template.

research-search MCP tools are called by their bare names (`search_papers`, `get_metadata`,
`verify_citation`, `find_related`) — no namespace prefix required.

## Workflow 3 — Citation Verification Report

```markdown
## Citation Verification Report

| # | Citation | ID | Source | Status | Notes |
|---|---------|----|--------|--------|-------|
| 1 | Smith et al., 2024, Lancet | PMID:39123456 | pubmed | ✅ Verified | — |
| 2 | Chen et al., 2023, NeurIPS | arXiv:2310.01234 | arxiv | ✅ Verified | — |
| 3 | Lee et al., 2023, Nature | — | — | ⚠️ Suspicious | Similarity 0.72 — candidate DOI:10.1038/xxxxx, needs manual check |
| 4 | Wang et al., 2022, JAMA | PMID:35678901 | pubmed | ❌ Mismatch | Year is 2021, not 2022 |
| 5 | Zhao et al., 2025, [unknown venue] | — | — | ❌ Not Found | No match across 4 sources (similarity < 0.6) |
```

**溯源规则：** `Source` 列为 `pubmed` 的行，正文引用/Notes 中必须额外附 "According to PubMed" 式声明 + DOI 链接（`https://doi.org/<DOI>`）；其余源（arxiv/crossref/semanticscholar）仅需 `Source` 列标注 + DOI（如有）。

**状态含义：**
- ✅ Verified — 相似度 ≥ 0.85，或 ID 直查（`get_metadata`）确认标题/作者/年份匹配
- ⚠️ Suspicious — 相似度 0.6–0.85，需人工核对 `candidates` 中的最可能匹配项
- ❌ Mismatch — 找到对应文献但关键信息（作者/年份/期刊）不符，需报告具体差异
- ❌ Not Found — 相似度 < 0.6，或四源均未命中，或 MCP 调用报错
