# Research-Powers 用户手册

> **版本**: 1.0.0 | **仓库**: https://github.com/Stefansong/research-powers | **命令前缀**: `/rp:`

---

## 目录

1. [这是什么](#1-这是什么)
2. [安装](#2-安装)
3. [冷启动：5 个初始问题](#3-冷启动5-个初始问题)
4. [领域路由（Domain Routing）](#4-领域路由domain-routing)
5. [完整工作流（Pipeline）](#5-完整工作流pipeline)
6. [21 个 Skill 速查表](#6-21-个-skill-速查表)
7. [21 个 `/rp:` 斜杠命令](#7-21-个-rp-斜杠命令)
8. [3 个领域包](#8-3-个领域包)
9. [`research-search` MCP Server](#9-research-search-mcp-server)
10. [6-Gate 投稿前验证 与 4 审稿人模拟](#10-6-gate-投稿前验证-与-4-审稿人模拟)
11. [常见场景示例](#11-常见场景示例)
12. [常见问题 FAQ](#12-常见问题-faq)

---

## 1. 这是什么

Research-Powers（RP）是一套**全领域科研方法论框架**，以 Claude Code Plugin 的形式运行，覆盖医学、AI/计算机科学/工程、自然科学等领域。它解决一个核心问题：

> AI 辅助做科研时会跳过文献调研、用错方法、忽略报告规范、生成不可复现的分析、编造引用——不论研究属于哪个领域，这些问题都一样存在。

RP 用 **21 个领域中立的 skill** 覆盖从"我想研究一个课题"到"论文/稿件投出去"的完整流程，在关键节点设置**强制门控**（没有分析计划就不能跑统计、稿件没过 6-Gate 验证就不能说"可以投了"），并把所有**领域相关**的知识（报告规范、期刊/会议模板、伦理规则）放进可插拔的**领域包**（`domains/medical`、`domains/ai-cs`、`domains/natural-science`），按用户的研究领域动态加载。

设计灵感来自 [Superpowers](https://github.com/obra/superpowers)（软件工程方法论框架），并由 Med-Research-Powers（MRP，纯医学版本）泛化而来——MRP 继续独立维护，RP 是面向多领域的新项目，两者此后各自独立演进（详见 README 的"与 MRP 的关系"一节）。

---

## 2. 安装

### 方式 1：Claude Code Plugin（推荐）

```bash
git clone https://github.com/Stefansong/research-powers.git
```

然后在 Claude Code 中执行：

```
/plugin install ./research-powers
```

重启 Claude Code 后，每次新 session 会自动触发 `hooks/session-start.sh`，看到 RP 的引导信息、当前项目状态（`.rp-state.json`，如果存在）和用户画像（`.rp-user-profile.json`，如果存在）。

### 方式 2：交互式安装脚本

```bash
git clone https://github.com/Stefansong/research-powers.git
cd research-powers
./install.sh
```

安装脚本会检测操作系统、找到 Claude Code 配置目录，并提供三种安装方式（Plugin / 复制 / 符号链接）；复制和符号链接方式不会启用 session-start hook。

### Python 依赖（可选）

RP 的核心 skill 不依赖 Python。若需要以下功能，安装对应依赖：

```bash
pip install python-docx          # manuscript-export 导出 .docx
pip install scipy statsmodels matplotlib pandas numpy   # 统计分析 + 图表脚本
pip install mcp requests         # research-search MCP server（若需本地手动调试）
```

### 验证安装

```
/rp:using-rp
```

或直接说"帮我设计一个研究"——RP 会自动路由。

---

## 3. 冷启动：5 个初始问题

首次在项目目录中使用 RP、且该目录下没有 `.rp-user-profile.json` 时，`hooks/session-start.sh` 会要求 Claude **在第一个 skill 触发前**逐一（一次一个）询问用户以下 5 个问题，并把答案写入 `.rp-user-profile.json`：

| # | 问题（原文见 `hooks/session-start.sh`） | 用途 |
|---|---------------------------------------|------|
| 1 | **Research domains?**（multi-select: medical / ai-cs / natural-science / other）研究领域？可多选 | 写入 `profile.domains[]`——**决定后续加载哪些领域包**，是整个领域路由机制的入口 |
| 2 | **Role?**（PI / PhD / engineer / postdoc / other）身份角色？ | 用于调整解释深度和建议措辞 |
| 3 | **Venues you usually target?**（journals and/or conferences）常投的期刊/会议？ | 预填 `venue-selection` 的候选梯队 |
| 4 | **Familiar statistical/analysis methods?** 熟悉的统计/分析方法？ | 用于 `study-design` / `statistical-analysis` 调整推荐深度（`methods_familiar` vs `methods_unfamiliar`） |
| 5 | **Preferred analysis tool?**（Python / R / MATLAB / SPSS / other）偏好的分析工具？ | 决定 `data-analysis-planning` 生成的脚本模板语言 |

- 这 5 个问题**必须逐一提问**，不能一次性抛给用户；用户也可以说"跳过"以后再补充。
- 其中第 1 个问题（`domains`）是**必填项**——没有它，`using-research-powers` 无法确定加载哪个/哪些领域包，只能退回到 skill 内置的通用指引。
- 后续使用中，`.rp-user-profile.json` 会随交互自动更新（例如 `venue-selection` 完成后更新 `favorite_journals`），不再打扰用户。

---

## 4. 领域路由（Domain Routing）

这是 RP 相对 MRP 唯一新增的核心机制：**核心 21 个 skill 保持领域中立，领域知识全部由 `domains/` 下的领域包提供，运行时按用户 profile 路由。**

### 4.1 机制

1. `.rp-user-profile.json` 的 `profile.domains` 是一个**数组**，可以有多个值，例如：
   ```json
   { "profile": { "domains": ["medical", "ai-cs"] } }
   ```
   这代表一位**医学 AI 研究者**——既要满足医学规范，也要满足 AI/CS 规范。
2. 每个领域包根目录有一个 `manifest.yaml`：
   ```yaml
   id: medical
   name: 医学研究 / Medical Research
   literature_sources: [pubmed, crossref, semanticscholar]
   venue_types: [journal]
   ethics_level: strict
   default_standards_index: reporting-standards/standards-index.yaml
   ```
   声明该领域的文献源优先级、期刊/会议类型、伦理审查严格程度。
3. 任何需要领域内容的 skill（`reporting-standards`、`venue-selection`、`research-ethics`、`study-design` 等）都会对 `domains.length` 中**每一个激活的领域**读取 `${CLAUDE_PLUGIN_ROOT}/domains/<id>/...`，然后**取并集**，而不是只取第一个或随便选一个。
4. **多领域并集示例**（medical + ai-cs 的医学 AI 研究者）：
   - `reporting-standards` 同时检查 medical 包的 TRIPOD+AI 系列规范 **和** ai-cs 包的 NeurIPS Paper Checklist / Model Cards
   - `venue-selection` 同时给出期刊候选（如 npj Digital Medicine）**和**会议候选（如 MICCAI / NeurIPS）
   - `research-ethics` 取两个包 `ethics.yaml` 的并集（人类受试者伦理 + 模型双重用途 dual-use 评估）
5. **降级策略**：如果用户的研究领域不在 3 个现有包的覆盖范围内（如社会科学、心理学），对应 skill 会退回到**内置的通用指引**，并提示可参照 `domains/_schema.md` 贡献一个新的领域包（4 个必需文件：`manifest.yaml`、`reporting-standards/standards-index.yaml`、`venue-templates.yaml`、`ethics.yaml`）。

### 4.2 会话开始时会看到什么

`hooks/session-start.sh` 在每次 `startup`/`clear`/`compact` 时运行，会：
- 显示 `.rp-state.json`（若存在）——上次完成到哪一步、建议的下一步
- 显示 `.rp-user-profile.json`（若存在），并提醒 Claude "注意 domains 数组——它决定加载哪些领域包"
- 若 `.rp-user-profile.json` 不存在 → 触发第 3 节的 5 个冷启动问题
- 检查 `python-docx` 是否安装（`manuscript-export` 依赖）
- 若是新项目（无 `.rp-state.json`），额外打印一份快速路由表

---

## 5. 完整工作流（Pipeline）

```
research-question-formulation → literature-synthesis → study-design → venue-selection →
data-analysis-planning → data-collection-tools → [用户执行数据收集] →
statistical-analysis → figure-generation →
manuscript-writing → manuscript-export → pre-submission-verification →
submission-preparation → [投稿] → revision-response
```

4 个**硬性确认点（Hard Checkpoint）**——`study-protocol.md`（study-design 后）、`analysis-plan.md`（data-analysis-planning 后）、`venue-selection-report.md`（venue-selection 后）、`submission-readiness-report.md`（pre-submission-verification 后）——锁定不可逆决策，必须获得用户**明确**确认（"无响应"不算通过）。其余步骤支持灵活推进和 Fast-Track Mode（用户说"一直做到最后"时，仅在硬性确认点暂停）。

**辅助 skill**（不在主线上，随时可调用）：`academic-search`、`citation-export`、`reporting-standards`、`peer-review-simulation`、`research-ethics`、`team-collaboration`。

**1% Rule**：只要有 1% 的可能性某个 skill 适用，Claude 就会检查并调用它，宁可多调用也不跳过。

**Checkpoint 报告协议**：每个 skill 完成后必须向用户输出结构化报告（生成的文件、关键发现、需要注意的事项、建议的下一步），并等待确认才能进入下一步——禁止静默跳转。完整报告格式和确认规则见 `skills/using-research-powers/SKILL.md`。

---

## 6. 21 个 Skill 速查表

| Skill | 用途 | 触发 |
|-------|------|------|
| **research-question-formulation** | 把模糊想法变成清晰的问题 + 假设 | "我想研究..."、"这个课题怎么样"、"帮我想想选题"、"科学问题" |
| **literature-synthesis** | 系统检索并综合文献，找研究空白（PRISMA + gap map） | "帮我查文献"、"文献综述"、"research gap"、"这个领域有什么研究" |
| **academic-search** | 跨 PubMed/arXiv/CrossRef/Semantic Scholar 检索、验证引用真实性 | "检索文献"、"查论文"、"verify reference"、"DOI"、"PMID"、"arXiv"、"文献真实性" |
| **citation-export** | 导出参考文献为 `.ris`/`.bib`/`.enw` | "导出参考文献"、"EndNote"、"Zotero"、"BibTeX"、"citation export" |
| **study-design** | 设计任意类型研究方案（实验/观察/benchmark/仿真/定性/问卷统一路由） | "研究设计"、"样本量"、"protocol"、"实验设计"、"benchmark 设计"、"仿真"、"RCT"、"问卷" |
| **venue-selection** | 选择目标期刊或会议（打分匹配 + 3 级梯队） | "投哪个期刊"、"投哪个会议"、"选刊"、"选会"、"venue"、"impact factor"、"CORE ranking" |
| **data-collection-tools** | 根据研究方案生成标注表/问卷/爬虫脚本/仪器日志模板 | "生成标注表"、"做个数据收集表"、"写推理脚本"、"CRF"、"REDCap" |
| **data-analysis-planning** | 在执行前编写分析计划（statistical-analysis 的前置条件） | "帮我分析数据"、"用什么统计方法"、"分析策略"、"SAP" |
| **statistical-analysis** | 在真实数据上执行分析（要求已完成分析计划） | "跑分析"、"统计检验"、"回归"、"生存分析"、"差异分析"、"帮我算" |
| **figure-generation** | 生成发表级图表（期刊/会议风格、≥300 DPI、色盲友好） | "画图"、"做图"、"可视化"、"Figure"、"热图"、"箱线图"、"ROC"、"生存曲线"、"森林图" |
| **manuscript-writing** | 撰写原创研究/综述/会议论文，按目标 venue 规格 | "写论文"、"写稿子"、"写Methods"、"写综述"、"manuscript"、"conference paper" |
| **manuscript-export** | 把 Markdown 导出为按 venue 格式排版的 `.docx` | "导出Word"、"生成docx"、"投稿格式"、"排版"、"export manuscript" |
| **reporting-standards** | 匹配研究类型对应的报告规范并检查合规性 | "检查规范"、"CONSORT"、"STROBE"、"PRISMA"、"checklist"、"DECIDE-AI" |
| **peer-review-simulation** | 投稿前模拟同行评审（4 位审稿人 + 8 维度打分） | "帮我审一下"、"有什么问题"、"投稿前检查"、"模拟审稿"、"reviewer会怎么看" |
| **pre-submission-verification** | **强制** 6-Gate 终检，全部通过才能投稿 | "写完了"、"可以投了"、"定稿"、"差不多了"、"投稿" |
| **submission-preparation** | 撰写 cover letter + 投稿系统指引 | "cover letter"、"投稿信"、"致编辑信"、"ScholarOne"、"EditorialManager" |
| **revision-response** | 制定修改策略 + 逐点回复审稿意见 | "怎么改"、"修改策略"、"大修"、"小修"、"审稿意见"、"rebuttal" |
| **research-ethics** | 检查 IRB/IACUC、知情同意、数据隐私、AI 伦理/双重用途、生物安全 | "伦理"、"IRB"、"知情同意"、"数据隐私"、"IACUC"、"dual-use"、"利益冲突" |
| **team-collaboration** | 多 Agent 并行处理独立科研子任务 | "多人协作"、"并行分析"、"分工"、"同时做"、"parallel" |
| **using-research-powers** | 编排器——路由、领域路由、确认点、流水线状态、用户记忆 | 任何研究相关意图（论文、数据分析、统计、图表、文献、研究设计、伦理、投稿、benchmark、实验） |
| **writing-rp-skills** | 创建、测试或改进一个 RP skill 或领域包 | "写新skill"、"创建技能"、"改进skill"、"贡献skill"、"贡献领域包" |

---

## 7. 21 个 `/rp:` 斜杠命令

每个 skill 都能通过自然语言自动触发，斜杠命令提供直接入口。命令名与调用的 skill 名并非总是一致（见下表右列），完整实现见 `commands/*.md`。

| 命令 | 调用的 Skill |
|------|-------------|
| `/rp:research-question-formulation` | research-question-formulation |
| `/rp:literature-synthesis` | literature-synthesis |
| `/rp:academic-search` | academic-search |
| `/rp:citation-export` | citation-export |
| `/rp:study-design` | study-design |
| `/rp:venue-selection` | venue-selection |
| `/rp:data-collection-tools` | data-collection-tools |
| `/rp:data-analysis-planning` | data-analysis-planning |
| `/rp:statistical-analysis` | statistical-analysis |
| `/rp:figure-generation` | figure-generation |
| `/rp:write-manuscript` | manuscript-writing |
| `/rp:manuscript-export` | manuscript-export |
| `/rp:reporting-standards` | reporting-standards |
| `/rp:peer-review-simulation` | peer-review-simulation |
| `/rp:pre-submission-verification` | pre-submission-verification |
| `/rp:submission-preparation` | submission-preparation |
| `/rp:revision-response` | revision-response |
| `/rp:research-ethics` | research-ethics |
| `/rp:team-collaboration` | team-collaboration |
| `/rp:using-rp` | using-research-powers |
| `/rp:writing-rp-skills` | writing-rp-skills |

详细的分阶段命令说明见 `README.md` / `README_CN.md` 的"21 个斜杠命令"一节。

---

## 8. 3 个领域包

| 领域包 | 规范数 | 期刊/会议数 | `ethics_level` | `literature_sources` 优先级 |
|--------|--------|------------|----------------|---------------------------|
| **medical** | 41 | 234 | strict | pubmed → crossref → semanticscholar |
| **ai-cs** | 5 | 14 | standard | arxiv → semanticscholar → crossref |
| **natural-science** | 3 | 10 | standard | crossref → semanticscholar → arxiv |
| **总计** | **49** | **258** | — | — |

- `medical` 包的报告规范内容从 MRP 移植（复制而非引用），此后独立演进。
- `ai-cs` 包覆盖 NeurIPS Paper Checklist、Model Cards、Datasheets for Datasets 等 ML 领域惯例。
- `natural-science` 包刻意精简，只覆盖跨自然科学子领域通用的规范（ARRIVE 2.0、FAIR 数据原则、IMRaD + 数据可用性声明），学科专属标准（如晶体学 CIF 校验）留待后续按 `domains/_schema.md` 贡献。
- 每个包的完整结构见 `domains/_schema.md`；一致性由 `tools/check_consistency.py` 保证。

---

## 9. `research-search` MCP Server

RP 内置的 MCP server（`mcp-server/server.py`）通过 `.claude-plugin/plugin.json` 的 `mcpServers` 声明式注册，Claude Code 启动时自动加载，无需手动配置。

**4 个数据源**：PubMed（NCBI E-utilities）、arXiv（Atom API）、CrossRef（REST，跨领域 DOI 权威）、Semantic Scholar（S2 Graph API，引用网络）。

**5 个工具**：
- `search_papers(query, sources?, filters?)` —— 多源并查，按当前激活领域包的源优先级合并排序
- `get_metadata(ids)` —— PMID / DOI / arXiv ID 统一解析
- `verify_citation(citation_text)` —— 引用真实性验证（防幻觉），供 `pre-submission-verification` Gate 3 直接调用
- `find_related(id)` —— 基于引用网络的 snowball 检索
- `export_citations(ids, format)` —— 导出为 ris/bibtex/enw，供 `citation-export` 调用

本地手动测试：`python3 mcp-server/server.py`（stdio 模式）。详见 `mcp-server/README.md`。

---

## 10. 6-Gate 投稿前验证 与 4 审稿人模拟

`pre-submission-verification` 在用户说"写完了"/"可以投了"时自动触发，是**强制**关卡，任何一个 Gate 不通过都会阻止投稿：

| Gate | 检查内容 |
|------|---------|
| 1 | 报告规范合规（取当前激活领域包规范的并集） |
| 2 | 统计完整性（效应量 + CI，不只 p 值） |
| 3 | **Claim Verification**——引用真实性（经 `research-search` MCP）、数据一致性、claims-evidence 对应、AI 幻觉检测 |
| 4 | 图表质量（字体、DPI、色盲友好） |
| 5 | 伦理合规（IRB/IACUC、知情同意、COI、数据可用性） |
| 6 | 形式检查（字数、参考文献数、关键词、缩写展开） |

`peer-review-simulation` 用 4 位独立审稿人（方法学专家、领域专家、学术编辑、Devil's Advocate）在 8 个维度上做 0–100 量化打分，并按目标 venue 的层级校准分数，最终给出 Accept/Minor/Major/Reject 的编辑预测，直接为 `revision-response` 提供输入。

---

## 11. 常见场景示例

### 场景 1：从零开始一个跨领域 AI 研究

```
你："我想研究一个 Transformer 模型在 ICU 早期脓毒症检测上的表现"
```

RP 依次触发：`research-question-formulation`（明确问题+假设）→ `literature-synthesis`（PubMed+arXiv+CrossRef+Semantic Scholar 检索）→ `study-design`（识别为 AI/ML 类型，同时提示 medical+ai-cs 双规范）→ `venue-selection`（给出期刊+会议双轨候选）→ 后续按 pipeline 走。

### 场景 2：稿件写完了要投稿

```
你："稿件差不多写完了，帮我检查一下再投 npj Digital Medicine"
```

自动触发 `pre-submission-verification`：Gate 1 检查 TRIPOD+AI（medical 包）；如果 profile 中也有 ai-cs 领域，同时检查 NeurIPS Checklist；Gate 3 用 `research-search` MCP 逐条核验引用真实性。

### 场景 3：纯 AI/CS 会议投稿，无医学内容

```
你："我要投 NeurIPS，帮我看看 checklist 齐不齐"
```

`.rp-user-profile.json` 中 `domains: ["ai-cs"]`，`reporting-standards` 只加载 ai-cs 包内容（NeurIPS Paper Checklist、Model Cards），不会引入无关的医学规范。

---

## 12. 常见问题 FAQ

**Q: RP 会替我做科学判断吗？**
不会。RP 保证方法学正确、规范合规、结果可靠，但研究问题怎么定、数据怎么解读、结论的临床/工程意义是什么，必须由你判断。

**Q: 我的项目跨多个领域，会不会漏掉某个领域的规范？**
不会，只要 `.rp-user-profile.json` 的 `domains[]` 数组包含所有相关领域，涉及领域内容的 skill 都会取**并集**而不是只取一个。

**Q: 我的领域不在 medical/ai-cs/natural-science 里怎么办？**
对应 skill 会退回到内置通用指引，并提示你可以参照 `domains/_schema.md` 贡献一个新的领域包——加一个文件夹，21 个 skill 零改动。

**Q: 一定要走完整 pipeline 吗？**
不需要。21 个 skill 都可以单独调用。完整流水线的强制性只体现在 4 个 Hard Checkpoint 和"没有分析计划不能跑统计""没写完不能说要投稿"这类顺序依赖上。

**Q: 怎么贡献新的 skill 或领域包？**
阅读 `skills/writing-rp-skills/SKILL.md`。

---

*Research-Powers 由 BTCH Uro AI Lab 开发维护，从 Med-Research-Powers 泛化而来。灵感来自 [Superpowers](https://github.com/obra/superpowers) by Jesse Vincent。*
