# Research-Powers

[English](README.md) | [中文](README_CN.md)

**从假设到发表，覆盖任意研究领域——一个用 AI 强制执行研究方法论的框架，在坏科学发生之前就拦住它。**

Research-Powers（RP）是一个 [Claude Code](https://claude.ai/code) 插件，把 AI Agent 变成严谨的科研助手，覆盖医学、AI/计算机科学/工程、自然科学等多个领域。RP 不会让 AI 跳过文献综述、乱用统计方法、无视报告规范或编造引用，而是用带硬性确认点（Hard Checkpoint）的科研流水线、6 道投稿前验证关卡（Gate）、4 位审稿人模拟评审来强制执行研究纪律——不论你的研究属于哪个领域，离开你手上的稿件都应当经得起审计。

领域相关的知识（报告规范、期刊/会议模板、伦理规则）都放在可插拔的**领域包（domain pack）**里；21 个核心 skill 保持领域中立，按项目需要的领域包动态路由。

> **版本 1.0.0** · 21 个 skill · 21 个斜杠命令 · 3 个领域包 · MIT 许可证 · by BTCH Uro AI Lab

---

## 一览

| | |
|---|---|
| **Skill 数量** | 21 个，覆盖完整科研流水线 |
| **斜杠命令** | 21 个（`/rp:<name>`），直接调用 |
| **领域包** | medical / ai-cs / natural-science —— 共 49 条报告规范、258 个期刊/会议模板 |
| **文献检索 MCP** | 内置 `research-search` 服务——4 个数据源（PubMed、arXiv、CrossRef、Semantic Scholar），5 个工具 |
| **引用导出** | `.ris` / `.bib` / `.enw` —— EndNote、Zotero、BibTeX |
| **研究设计** | 实验、观察性、计算基准（benchmark）、仿真、定性、问卷——统一入口 |
| **投稿前验证** | 6 道强制关卡，通过 MCP 做引用/数据核验 |
| **同行评审模拟** | 4 位审稿人、8 个维度 0–100 量化打分 |
| **硬性确认点** | 4 个锁定不可逆决策的审批关卡 |
| **领域路由** | `.rp-user-profile.json` 的 `domains[]` 数组——多领域项目取需求并集 |

---

## 为什么需要 Research-Powers

AI 科研 Agent 在任何领域都会犯同样的错误。RP 用强制流程取代「尽力而为的猜测」：

| 没有 RP | 有了 RP |
|---|---|
| 直接开始跑分析 | 先明确研究问题和假设（结构化问题框架 + FINER；临床工作沿用 PICO） |
| 凭感觉挑一个「看起来对」的统计/评估方法 | 决策树根据**已验证**的前提假设和当前激活的领域包选择方法 |
| 随便用一个报告规范 | 按当前激活领域包匹配正确的规范——多领域取并集 |
| 写完论文就宣布「完成」 | 6 道验证关卡不通过就无法进入投稿 |
| 自信地编造引用 | `research-search` MCP 对每条引用做四源核验 |
| 只报告一个核心数字，不报告不确定性 | 强制要求效应量/置信区间或等价的不确定性报告 |
| AI/ML 数据随机切分 | 强制无泄漏切分，并对缺失的外部验证发出提醒 |
| 伦理审查等被问到才想起来 | 提前检查 IRB/IACUC、知情同意、数据隐私、双重用途、利益冲突 |

**核心理念——强制执行的工作流，而非建议：**

1. **先定义，后设计**——任何 protocol 之前先有结构化的问题和假设。
2. **先计划，后执行**——任何检验/实验运行之前先有分析计划（SAP）。
3. **先验证，后投稿**——6 道投稿前验证关卡，对照当前激活领域包的规范逐条检查。
4. **核心领域中立，领域包各自专精**——流水线逻辑不变，变的只是从 `domains/` 加载的规范、期刊/会议模板和伦理规则。

---

## 快速开始

### 作为 Claude Code 插件安装（推荐）

```bash
git clone https://github.com/Stefansong/research-powers
cd research-powers
```

在 Claude Code 中：

```
/plugin install ./research-powers
```

或者推送到 GitHub 之后：

```
/plugin install https://github.com/Stefansong/research-powers
```

插件安装法是唯一能同时启用 session-start hook（自动发现、领域路由、冷启动提问）的安装方式。

### 交互式安装脚本（备选）

```bash
git clone https://github.com/Stefansong/research-powers
cd research-powers
./install.sh
```

安装脚本会检测平台，提供三种安装方式（插件 / 复制 / 符号链接），并检查内置脚本和 MCP server 所需的 Python 依赖。

### 验证安装

开启一个新的 Claude Code 会话，尝试：

```
/rp:using-rp
```

或者直接说 *"帮我设计一个新视觉模型的 benchmark 研究"* 或 *"I want to design a study on AI-assisted diagnosis"*——RP 会自动路由到正确的 skill。

### 你的第一个项目

```
你：   "我想研究 Transformer 模型能否提高 ICU 生命体征早期脓毒症检测的效果"

RP：   使用 research-question-formulation 明确问题和假设
      → literature-synthesis 检索 PubMed + arXiv + CrossRef + Semantic Scholar
      → study-design（computational-benchmark）设计验证研究
      → venue-selection 选择目标期刊/会议
      → data-analysis-planning 编写分析计划
      → …（完整流水线，每步之后都有确认点）
```

首次使用时，RP 会询问你的研究领域（medical / ai-cs / natural-science / 其他，可多选），并写入 `.rp-user-profile.json`——这决定了后续每个 skill 会加载哪些领域包。

---

## 流水线

```
research-question-formulation → literature-synthesis → study-design → venue-selection →
data-analysis-planning → data-collection-tools → [用户执行数据收集] →
statistical-analysis → figure-generation →
manuscript-writing → manuscript-export → pre-submission-verification →
submission-preparation → [投稿] → revision-response
```

- **`study-design`** 是统一入口，覆盖实验、观察性、计算基准（benchmark）、仿真、定性、问卷/Delphi 等设计类型。
- **`venue-selection`** 同时覆盖期刊和会议（CORE 等级、截稿期、OpenReview 政策等）。
- 辅助 skill —— `academic-search`、`citation-export`、`reporting-standards`、`peer-review-simulation`、`research-ethics`、`team-collaboration` —— 在流水线的任意阶段都可以调用，不局限于某个固定环节。

### 硬性确认点（不可跳过）

真实研究中有四个决策一旦做出就不可逆。RP 把它们锁定在**明确的**用户确认之后——「不回应」永远不算通过：

| # | 确认点 | 出现时机 | 锁定内容 | 为什么重要 |
|---|---|---|---|---|
| HC #1 | **`study-protocol.md`** | `study-design` 完成后 | 研究类型、主要结局 | 事后更改主要结局 = outcome switching = 学术不端 |
| HC #2 | **`analysis-plan.md`** | `data-analysis-planning` 完成后 | 分析方法、分析策略 | 防 p-hacking 的核心机制；任何偏差都必须记录 |
| HC #3 | **`venue-selection-report.md`** | `venue-selection` 完成后 | 目标期刊/会议、格式规格 | 后续写作和排版格式都依赖这个选择 |
| HC #4 | **`submission-readiness-report.md`** | `pre-submission-verification` 完成后 | 投稿就绪状态 | 6 个 Gate 全部通过才能投稿 |

完整的数据流图见 `docs/architecture.md`；完整的确认协议和确认规则见 `docs/USER-MANUAL.md`。

---

## 21 个 Skill

Skill 会根据自然语言意图自动触发，不需要记忆命令。下面按流水线阶段分组列出。

### 提出问题

| Skill | 使用时机 |
|-------|--------|
| **research-question-formulation** | 一个模糊的想法需要变成清晰的问题+假设（FINER；临床工作用 PICO）。 |

### 检索文献

| Skill | 使用时机 |
|-------|--------|
| **literature-synthesis** | 系统检索并综合文献，寻找研究空白（PRISMA 流程 + gap map）。 |
| **academic-search** | 直接检索 PubMed/arXiv/CrossRef/Semantic Scholar，或验证某条引用是否真实存在。 |
| **citation-export** | 把检索到的参考文献导出为 EndNote（`.enw`）、Zotero（`.ris`）或 BibTeX（`.bib`）。 |

### 研究设计

| Skill | 使用时机 |
|-------|--------|
| **study-design** | 设计任意类型的研究方案——实验 / 观察性 / 计算基准 / 仿真 / 定性 / 问卷（统一入口）。 |
| **venue-selection** | 选择目标期刊或会议（打分匹配 + 分梯队策略）。 |

### 数据

| Skill | 使用时机 |
|-------|--------|
| **data-collection-tools** | 根据研究方案生成标注表、问卷、爬虫/推理脚本或仪器记录模板。 |

### 分析

| Skill | 使用时机 |
|-------|--------|
| **data-analysis-planning** | 在任何检验运行**之前**编写分析计划（是 statistical-analysis 的前置条件）。 |
| **statistical-analysis** | 在真实数据上执行分析（需要已完成的分析计划）。 |

### 图表

| Skill | 使用时机 |
|-------|--------|
| **figure-generation** | 生成发表级图表（期刊/会议风格、≥300 DPI、色盲友好配色）。 |

### 写作

| Skill | 使用时机 |
|-------|--------|
| **manuscript-writing** | 按目标期刊/会议规格撰写原创研究、综述或会议论文。 |
| **manuscript-export** | 把 Markdown 导出为按期刊/会议格式排版的 `.docx`。 |

### 投稿

| Skill | 使用时机 |
|-------|--------|
| **reporting-standards** | 匹配研究类型对应的报告规范并检查合规性。 |
| **peer-review-simulation** | 投稿前模拟同行评审（4 位审稿人 + 8 维度打分）。 |
| **pre-submission-verification** | **强制**的 6 道关卡终检——全部通过才能投稿。 |
| **submission-preparation** | 撰写 cover letter 和投稿系统指引（ScholarOne / Editorial Manager / OpenReview / CMT）。 |
| **revision-response** | 制定修改策略并撰写逐点回复。 |

### 伦理与元层

| Skill | 使用时机 |
|-------|--------|
| **research-ethics** | 检查 IRB/IACUC、知情同意、数据隐私/许可、AI 伦理与双重用途、生物安全；撰写伦理声明。 |
| **team-collaboration** | 项目适合多 Agent 并行处理独立子任务时使用。 |
| **using-research-powers** | 编排器——路由、领域路由、确认点、流水线状态、用户记忆。 |
| **writing-rp-skills** | 创建、测试或改进 RP 的 skill 或领域包。 |

---

## 21 个斜杠命令

每个 skill 都可以用自然语言触发；命令提供直接入口，格式为 `/rp:<command>`。

| 命令 | 调用的 Skill | 作用 |
|------|-------------|------|
| `/rp:research-question-formulation` | research-question-formulation | 把模糊想法变成问题+假设 |
| `/rp:literature-synthesis` | literature-synthesis | 多源文献检索与综合（PRISMA + gap map） |
| `/rp:academic-search` | academic-search | 检索 PubMed/arXiv/CrossRef/Semantic Scholar；验证引用 |
| `/rp:citation-export` | citation-export | 导出参考文献为 `.ris` / `.bib` / `.enw` |
| `/rp:study-design` | study-design | 设计任意类型的研究方案 |
| `/rp:venue-selection` | venue-selection | 选择最佳目标期刊或会议 |
| `/rp:data-collection-tools` | data-collection-tools | 根据研究方案生成标注工具/CRF/脚本 |
| `/rp:data-analysis-planning` | data-analysis-planning | 在执行前编写分析计划 |
| `/rp:statistical-analysis` | statistical-analysis | 执行已规划的分析 |
| `/rp:figure-generation` | figure-generation | 发表级图表 |
| `/rp:write-manuscript` | manuscript-writing | 撰写稿件（IMRaD / 综述 / 会议论文） |
| `/rp:manuscript-export` | manuscript-export | 把 Markdown 转换为按期刊/会议格式排版的 `.docx` |
| `/rp:reporting-standards` | reporting-standards | 匹配研究类型对应的报告规范 |
| `/rp:peer-review-simulation` | peer-review-simulation | 模拟同行评审（4 位审稿人 + 打分） |
| `/rp:pre-submission-verification` | pre-submission-verification | **强制**的 6 道投稿前检查 |
| `/rp:submission-preparation` | submission-preparation | Cover letter + 投稿系统指引 |
| `/rp:revision-response` | revision-response | 修改策略 + 逐点回复 |
| `/rp:research-ethics` | research-ethics | 伦理合规检查 + 声明撰写 |
| `/rp:team-collaboration` | team-collaboration | 多 Agent 并行科研任务 |
| `/rp:using-rp` | using-research-powers | 编排器——路由、领域包、流水线与确认点 |
| `/rp:writing-rp-skills` | writing-rp-skills | 创建、测试或改进 RP 的 skill/领域包 |

---

## 领域包

RP 的核心（21 个 skill）保持领域中立；领域相关的知识——报告规范、期刊/会议模板、伦理规则——都放在 `domains/<id>/` 下，运行时根据用户 profile 动态加载。

| 领域包 | 规范数 | 期刊/会议数 |
|--------|--------|------------|
| **medical** | 41 | 234 |
| **ai-cs** | 5 | 14 |
| **natural-science** | 3 | 10 |
| **总计** | **49** | **258** |

### 领域路由

1. `.rp-user-profile.json` 中的 `"domains"` 数组——可多选（例如 `["medical", "ai-cs"]` 对应医学 AI 研究者）。
2. 每个领域包都有一个 `manifest.yaml`，声明其 `literature_sources`（文献源优先级）、`venue_types`（期刊/会议类型）和 `ethics_level`（`strict` / `standard` / `minimal`）。
3. 需要领域内容的 skill 会读取每个激活领域对应的 `${CLAUDE_PLUGIN_ROOT}/domains/<id>/...`，并取**并集**——例如一篇医学 AI 稿件会同时对照 medical 包的 TRIPOD+AI 系列规范和 ai-cs 包的 NeurIPS 风格 checklist。
4. 如果某个领域尚未覆盖，skill 会退回到内置的通用指引，并提示可参照 `domains/_schema.md` 贡献新的领域包。

完整的领域路由讲解见 `docs/USER-MANUAL.md`；数据流图见 `docs/architecture.md`。

---

## `research-search` MCP Server

RP 内置一个通过 `plugin.json` 声明式注册的 MCP server（`mcp-server/server.py`），为 `academic-search`、`literature-synthesis` 以及 `pre-submission-verification` 中的引用核验提供支持。

### 4 个数据源

| 数据源 | 覆盖范围 |
|--------|---------|
| **PubMed** | 生物医学文献（NCBI E-utilities） |
| **arXiv** | 计算机科学 / 物理 / 数学预印本 |
| **CrossRef** | 跨领域 DOI 解析与元数据 |
| **Semantic Scholar** | 引用网络、相关文献推荐 |

### 5 个工具

| 工具 | 作用 |
|------|------|
| `search_papers` | 多源检索，按当前激活领域包的源优先级合并排序 |
| `get_metadata` | 将 PMID / DOI / arXiv ID 解析为完整元数据 |
| `verify_citation` | 验证某条引用是否真实存在（防幻觉） |
| `find_related` | 基于引用网络从种子文献做 snowball 检索 |
| `export_citations` | 导出为 `.ris` / `.bib` / `.enw`，供 `citation-export` 调用 |

---

## 与 Med-Research-Powers 的关系

Research-Powers 从 Med-Research-Powers（MRP）泛化而来；MRP 继续独立维护，服务于纯医学场景。RP 中的 `medical` 领域包是把 MRP 的报告规范和期刊模板**复制**过来的，而非引用——此后两个项目各自独立演进。

---

## 文档

- `docs/architecture.md` —— 核心 + 领域包架构、数据流、MCP 集成
- `docs/USER-MANUAL.md` —— 21 个 skill 速查表、领域路由、冷启动提问、`/rp:` 命令

## 许可证

MIT —— 详见 [LICENSE](LICENSE)。
