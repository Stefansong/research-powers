# 领域包结构约定（Domain Pack Schema）

每个领域包 `domains/<id>/` 必须包含（守卫强制）：

```
domains/<id>/
├── manifest.yaml                                  # 必需
├── reporting-standards/standards-index.yaml       # 必需（详细 checklist 可为同目录附加 yaml）
├── venue-templates.yaml                           # 必需
├── ethics.yaml                                    # 必需
└── study-templates/                               # 可选
```

## manifest.yaml 字段

```yaml
id: medical                       # == 目录名
name: 医学研究 / Medical Research
literature_sources: [pubmed, crossref, semanticscholar]   # research-search MCP 源优先级序
venue_types: [journal]            # journal | conference 的子集
ethics_level: strict              # strict | standard | minimal
default_standards_index: reporting-standards/standards-index.yaml
```

## venue-templates.yaml 条目 schema

```yaml
templates:
  - id: kebab-case-venue-id
    venue: Exact Venue Name
    type: journal            # journal | conference
    field: subfield tag
    word_limit: 4500         # 数字或 "no limit"
    abstract: "structured, 350 words"
    references: 50           # 数字上限或 "no limit"
    sections: [introduction, methods, results, discussion]
    notes: "特殊要求（reporting summary / rebuttal 政策 / LaTeX 模板等）"
defaults:
  fallback_family: standard  # 未匹配时 manuscript-export 用的格式家族
```

## reporting-standards/standards-index.yaml 条目 schema

```yaml
standards:
  - id: consort-2025
    name: CONSORT 2025
    items: 34
    for: "适用研究类型（一句话）"
    file: consort-2025.yaml   # 可选：详细 checklist 文件
```

## ethics.yaml 顶层键

`human_subjects` / `animal` / `data_privacy_licensing` / `ai_dual_use` / `biosafety_field`
每键为条目列表：`{item, requirement, applies_when}`。

## 贡献新领域包

1. 复制本 schema 建目录；2. 四个必需文件填实内容（venue ≥10 条、标准 ≥3 条）；
3. `python3 tools/check_consistency.py` 通过；4. 在 README 领域表加一行。
