---
name: citation-export
description: Use when exporting references to a citation manager. Triggers on "导出参考文献"、"EndNote"、"Zotero"、"BibTeX"、".ris"、".bib"、".enw"、"参考文献文件"、"citation export".
---

# Citation Export

## Overview

把已验证的引用一键导出为 `.ris` / `.bib` / `.enw`，供 EndNote/Zotero/BibTeX 导入——**绝不导出未经 `verify_citation` 确认的条目**，防止幻觉引用进入引用管理软件。

## When to Use

- 已用 `academic-search` 检索/验证出一批文献，需要生成 EndNote/Zotero/BibTeX 可导入的文件
- 稿件已有 `references.md`（含 DOI/PMID/arXiv ID），需要转换为投稿系统或引用管理软件要求的格式
- `pre-submission-verification` 完成 Gate 3（引用真实性）后，需要把最终确认的引用清单固化为文件

## When NOT to Use

- 只需要把引用格式化进正文/参考文献列表（如 Vancouver/APA 排版）→ 这是 `manuscript-writing` 的事，本 skill 只产出结构化文件，不做正文内排版
- 文献检索、批量元数据获取、引用真实性验证本身 → `academic-search`（本 skill 的前置依赖，见衔接规则）

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：无——导出格式（ris/bibtex/enw）与领域无关；若需要为缺失字段（无 DOI/无年份）回补检索，默认检索源取激活领域包 `manifest.yaml` 的 `literature_sources`（与 `academic-search` 一致）。

- 对每个激活领域 `<d>`，若需回补缺失字段，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/manifest.yaml` 取 `literature_sources`
- **多领域取并集**（例：medical+ai-cs 同时用 pubmed + arxiv 回补缺失字段）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

### Step 1: 收集并验证 ID

输入可为 DOI/PMID/arXiv ID 列表、`academic-search` 的检索结果、或 manuscript/`references.md`。
自由文本引用先经 `academic-search` 的 `verify_citation` 得到 ID；**验证失败的条目单独列出，绝不写入导出文件**。

### Step 2: 导出

调 research-search MCP：`export_citations(ids=[...], format="ris"|"bibtex"|"enw")` → 返回 `{format, content, count}`（工具签名以 `academic-search` 的 MCP Tool Reference 表为准——两个 skill 保持一致，不额外传 `output_path`）。
将返回的 `content` 写入本地文件 `references.<ext>`（ris→`.ris`、bibtex→`.bib`、enw→`.enw`）。

MCP 不可用时降级 CLI：
`python3 ${CLAUDE_PLUGIN_ROOT}/mcp-server/converters.py --format ris --in refs.json --out references.ris`
（`refs.json` 为 `get_metadata` 输出的记录数组）

### Step 3: 导入指引 + 校验报告

输出：文件路径、条目数、缺字段警告表（无 DOI/无年份的条目）、目标软件导入步骤
（EndNote: File→Import→RIS；Zotero: File→Import；LaTeX: `\bibliography` 引用 `.bib`）。

## Output

| 产物 | 说明 |
|------|------|
| `references.ris` / `.bib` / `.enw` | 按所选格式生成的引用文件，仅含已验证条目 |
| 校验报告 | 条目数、验证失败列表（未写入文件）、缺字段警告（无 DOI/无年份） |
| 导入指引 | 按目标软件给出具体导入步骤（EndNote/Zotero/LaTeX） |

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "幻觉引用直接导出" | 必须先经 `verify_citation` 确认存在，验证失败的条目绝不写入导出文件 |
| ".bib 的 key 冲突无所谓" | converters 自动按「作者+年+首词」slug 去重，冲突条目会重命名而非覆盖 |
| "中文期刊名要翻译成英文" | 保留原名，不翻译——翻译会导致引用管理软件无法匹配原刊 |
| "格式随便选一个都能用" | EndNote 用 `.ris`（通用）或 `.enw`（legacy），LaTeX 用 `.bib`——选错格式目标软件可能无法正确解析字段 |
| "导出一次就不用管缺失字段了" | 无 DOI/无年份的条目仍会被导出，但需在校验报告中提醒用户人工补全 |

## Convergence

当以下条件全部满足时完成：
1. 目标格式的文件已生成（`references.ris`/`.bib`/`.enw`）
2. 校验报告 0 error（验证失败条目已单独列出且未写入文件）
3. 缺字段警告已呈现给用户
4. 用户已确认文件成功导入目标软件（或明确表示无需确认）

## Red Flags — STOP

- **禁止导出未经 `verify_citation` 验证的条目**——这是本 skill 存在的核心防线
- research-search MCP 报错/不可用 → 走 CLI 降级路径，不要伪造导出内容
- ID 对应的元数据缺关键字段（标题/作者）→ 明确警告，不要编造字段填补

## 衔接规则

### 前置依赖
- **强制**：导出前必须先经 `academic-search` 的 `verify_citation`/`get_metadata` 确认引用真实存在

### 强制衔接
- 无——本 skill 是终端产出步骤，导出完成后流程结束（除非用户继续要求其他格式）

### 可选衔接
- `pre-submission-verification` 的 **Gate 3**（引用真实性验证）可复用本 skill 的校验报告作为佐证
- 导出的文件可直接附入 `submission-preparation` 的投稿材料包
