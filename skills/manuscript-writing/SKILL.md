---
name: manuscript-writing
description: Use when drafting a research manuscript (original research, review, or conference paper). Triggers on "写论文"、"写稿子"、"写Methods"、"写综述"、"manuscript"、"conference paper"、"systematic review"、"meta-analysis".
---

# Manuscript Writing

## Overview

撰写研究稿件——支持期刊原创研究（IMRaD）、五类综述（Narrative / Systematic / Meta-Analysis / Scoping / Mini-Review）与会议论文（Conference Paper，含独立 Related Work 节、页数硬限制、LaTeX 模板提示、double-blind 匿名化）。每种类型的字数/页数上限、摘要格式、章节结构、附录政策等均从当前激活领域包的 `venue-templates.yaml` 按目标 venue 条目读取——本 skill 不在内部维护任何期刊/会议清单。不允许虚构数据、结果或参考文献。

## When to Use

- 写论文、写综述、写会议论文、写摘要、写各个章节
- 已确定目标 venue（期刊或会议）需要按其规范撰写正文

## When NOT to Use

- 格式排版导出 .docx → `manuscript-export`
- 检查投稿规范/报告 checklist 是否满足 → `reporting-standards`
- 还没有目标 venue → 先 `venue-selection` 确定期刊/会议，再回来精确套用模板（未选定前仍可先用通用 IMRaD/综述结构起草）

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`venue-templates.yaml`（目标 venue 的字数/页数上限、摘要格式、章节结构、附录/LaTeX/匿名化等特殊要求）

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

### Step 1: 确定文章类型（Article Type Router）

**写作前必须先确定文章类型。** 不同类型有不同的结构、前置依赖和写作流程。

```
用户需求 → 什么类型？
  ├── 有自己的数据/实验结果？
  │     ├── 投期刊？ → Original Research (IMRaD)
  │     └── 投会议（有 CFP 页数/格式要求）？ → Conference Paper
  └── 综合已有文献？
        ├── 需要系统检索 + PRISMA？
        │     ├── 需要统计合并？ → Meta-Analysis（含 Network Meta-Analysis 扩展）
        │     ├── 目的是映射证据范围？ → Scoping Review
        │     └── 目的是回答特定问题？ → Systematic Review
        ├── 短篇聚焦 (≤3000字)？ → Mini-Review
        └── 自由组织主题？ → Narrative Review
```

| 类型 | 代号 | 结构 | 典型字数/页数 | 报告规范 |
|------|------|------|---------|---------|
| Original Research | `original` | IMRaD | 3000-5000 字 | 按 reporting-standards 领域包匹配（如 medical: CONSORT/STROBE/TRIPOD） |
| Conference Paper | `conference` | IMRaD + Related Work | 按 venue `word_limit` 的**页数**语义（常见 6-10 页） | 依 venue（IEEE/ACM/NeurIPS 类多自带 reproducibility checklist） |
| Narrative Review | `narrative` | 主题式 | 4000-8000 字 | 无强制 |
| Systematic Review | `systematic` | PRISMA | 6000-12000 字 | PRISMA 2020 |
| Meta-Analysis | `meta` | PRISMA + Stats | 6000-12000 字 | PRISMA 2020 + MOOSE |
| Scoping Review | `scoping` | 映射式 | 5000-10000 字 | PRISMA-ScR |
| Mini-Review | `mini` | 短篇聚焦 | 2000-3000 字 | 无强制 |

多个类型同时命中时（罕见，如"系统综述+meta"）以更具体的类型为准（Meta-Analysis 优先于 Systematic Review，两者共用 Step 5.D 小节）。

### Step 2: 加载前置依赖（Prerequisites，按类型 + 按章节）

#### Original Research（期刊原创）

| 章节 | 前置依赖 | 必须/推荐 |
|------|---------|----------|
| Methods | `study-protocol.md` + `analysis-plan.md` | 必须 |
| Introduction | `research-question.md` + `literature-synthesis-summary.md` | 必须 |
| Results | `results-summary.md` + 图表文件 | 必须 |
| Discussion | Results 章节已完成 | 必须 |
| Abstract | 全文各章节已完成 | 必须 |
| Title | Abstract 已完成 | 推荐 |

**可以在没有 `results-summary.md` 的情况下先写 Methods 和 Introduction。**

#### Conference Paper（会议论文）

| 章节 | 前置依赖 | 必须/推荐 |
|------|---------|----------|
| 全文 | `venue-selection-report.md` 已确认目标会议，或用户明确指定 CFP 页数/格式/匿名化政策 | 必须 |
| Methods/Experiments | `study-protocol.md` + `analysis-plan.md`（或等效实验设计记录） | 必须 |
| Introduction + Related Work | `research-question.md` + `literature-synthesis-summary.md` | 必须 |
| Results | `results-summary.md` + 图表文件 | 必须 |
| ai-cs 域：可复现性材料 | 代码仓库/超参数记录/计算资源日志 | 推荐（多数 venue 要求） |

#### Narrative Review

| 前置依赖 | 必须/推荐 |
|---------|----------|
| `literature-synthesis-summary.md` + `literature-references.md` | 必须 |
| `venue-selection-report.md` | 推荐 |
| `research-question.md` | 推荐（帮助聚焦范围） |

#### Systematic Review / Meta-Analysis

| 前置依赖 | 必须/推荐 |
|---------|----------|
| 系统综述注册号（如 PROSPERO，或适用注册库） | 必须（SR/MA） |
| `search-strategy.md` + `screening-log.md` | 必须 |
| `literature-references.md` | 必须 |
| PRISMA 2020 Checklist | 必须 |
| 偏倚评估结果（RoB 2 / NOS / ROBINS-I 等） | 必须 |
| Meta 分析统计结果 + 森林图（仅 Meta） | 必须 |

#### Scoping Review

| 前置依赖 | 必须/推荐 |
|---------|----------|
| `search-strategy.md` + `screening-log.md` | 必须 |
| `literature-references.md` | 必须 |
| PRISMA-ScR Checklist | 必须 |
| Evidence Map / Charting Table | 必须 |

#### Mini-Review

| 前置依赖 | 必须/推荐 |
|---------|----------|
| 主题明确 | 必须 |
| `literature-references.md` | 推荐 |

### Step 3: 加载 Venue 模板（期刊或会议模板）

**写作前必须加载目标 venue（期刊或会议）的格式规范。**

```
加载流程：
1. 从 venue-selection-report.md 获取目标期刊/会议（venue）id
2. 按 Domain Routing，从激活领域包 ${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml
   按 id 查找对应条目，读取字段：type（journal/conference）、word_limit、abstract、
   references、sections、notes
3. 按 type 解释 word_limit：
   - type = journal → word_limit 是**字数**上限
   - type = conference → word_limit 字段语义改为**页数**上限（IEEE/ACM/NeurIPS 类多以
     页数而非字数限制正文长度）
4. 写作过程中实时对照检查是否超限；页数无法逐段精确核算，按模板字号/单双栏格式估算，
   精确核验留给 `manuscript-export`（生成 .docx 后统计）与 `pre-submission-verification`
```

**如果目标 venue 不在任何已激活领域包的模板库中：** 用 WebSearch 检索该期刊/会议的
"Instructions for Authors" / "Call for Papers" 页面，提取关键规范（字数或页数、摘要格式、
章节结构、参考文献格式、附录政策、是否 double-blind）临时构建配置，并提示用户可将其贡献进
对应领域包（见 `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md`）。

**不在本 skill 内维护任何期刊/会议清单** —— 所有条目的字数/页数、摘要格式、参考文献样式、
特殊要求（如 Nature 家族 Reporting Summary、Lancet 家族 Research in Context panel、JAMA
家族 Key Points box、IEEE/ACM/NeurIPS 类的 LaTeX 模板与匿名化政策）均以各领域包的
`venue-templates.yaml`（`templates:` 顶层键）为唯一数据源，按 venue id 查找。

### Step 4: 写作通用规则（所有类型适用）

#### 分节写作规则

**不按论文最终顺序写，按写作效率顺序**：

- 原始研究 / 会议论文：Methods/Experiments（最客观）→ Results → Introduction（+ Related
  Work，现在更清楚 gap 在哪）→ Discussion → Abstract（概括已完成全文）→ Title
- 综述类：Outline（确定主题板块）→ Thematic Sections → Introduction → Discussion/Future
  Directions → Conclusion → Abstract

各类型的具体章节内容规则见 Step 5 对应小节。

#### 占位符标记（Placeholder Markers）

内容暂缺时（数据未跑完、待补充文献、待用户提供）：

- 整段/整节缺失 → 用 `<!-- PLACEHOLDER: 说明缺什么 -->` 标记
- 行内待补内容 → 用 `[TBD]` / `[TODO]` / `[pending]` 标记

这些标记会被 `manuscript-export` 的 Placeholder 检测自动识别并在导出报告中列出位置——写作
过程中允许使用，但**导出投稿前必须清零**（见 Convergence 与 `pre-submission-verification`）。

#### 引用插入规则（Citation Insertion Rule）

- 正文引用按目标 venue 的 `references` 格式要求（见 `venue-templates.yaml` 条目）以
  作者-年份或数字上标占位插入，如 `(Smith et al., 2023)` 或 `^[3]^`
- **禁止凭记忆编造引用**——每条引用插入前必须先经 `academic-search` 的
  `verify_citation`（防幻觉）确认真实存在；未验证的引用一律标记
  `[CITATION NEEDED: <描述>]` 占位，禁止直接写入正式引用
- References 章节的最终格式化（.bib/.ris/.enw 转换、目标格式排版）由 `citation-export`
  skill 完成——本 skill 只负责在正文中正确插入引用并维护与元数据的对应关系
- 每条引用须可追溯到 `academic-search` 的验证记录（PMID/DOI/arXiv ID）

#### 语言规范（Language Rules）

- Methods/Results：过去时
- Introduction/Discussion：引用已有知识用现在时
- 综述主体：用现在时描述已有研究发现（"Smith et al. report that..."）
- 避免 "significantly" 的非统计学用法
- 避免 "prove"（用 "support" / "suggest"）
- 综述中避免过度罗列（"A found X. B found Y. C found Z."）→ 应综合性叙述

### Step 5: 按类型撰写正文

#### A. Original Research — IMRaD（期刊原创）

**Writing Order**: Methods → Results → Introduction → Discussion → Abstract → Title

**Section Rules**:

- **Methods**: 研究设计、参与者/数据、变量定义、统计方法（可复现程度）、伦理声明、样本量、
  软件版本
- **Results**: 参与者/数据流程图 → 基线表 → 主要结局 → 次要结局 → 亚组。**禁止**在
  Results 讨论意义
- **Introduction**: 漏斗形（背景 → 已知 → gap → 本研究目的）。通常 3-4 段
- **Discussion**: 主要发现 → 与文献比较 → 机制 → 意义 → 局限性 → 结论。**禁止**引入
  Results 中没有的数据
- **Abstract**: 结构化（Background/Methods/Results/Conclusions），250-350 字
- **Title**: 含研究设计类型 + 关键变量，≤20 词

**Output Structure**:

```
manuscript/
├── title-page.md
├── abstract.md
├── introduction.md
├── methods.md
├── results.md
├── discussion.md
├── references.md
└── supplementary.md
```

#### B. Conference Paper（会议论文）

适用：投向有明确 CFP（Call for Papers）、通常有页数硬限制和 Related Work 要求的会议
（IEEE / ACM / NeurIPS / ACL 类等）。

**Writing Order**: Methods/Experiments → Results → Related Work → Introduction → Discussion
/ Conclusion → Abstract → Title

**Section Rules**:

- **页数硬限制**：按 Step 3 加载的目标 venue `word_limit` 字段的**页数**语义执行——写作
  过程中持续对照估算篇幅，接近上限时优先精简 Related Work 和 Discussion，**不允许**为了
  塞进页数而删减 Methods 的可复现性细节
- **Related Work 独立成节**：不并入 Introduction；批判性对比已有工作而非罗列，明确指出
  本文与最接近工作的差异
- **Contributions 列表**：放在 Introduction 末尾，用 2-4 条 bullet 明确列出本文贡献
  （方法/发现/资源），供 Related Work 和 Discussion 呼应
- **Methods/Experiments 可复现性小节**：
  - 通用：数据集/任务定义、评测协议、基线选择理由
  - **ai-cs 域细化**（Domain Routing 激活 `ai-cs` 时）：代码/数据可得性声明、超参数表
    （learning rate、batch size、epochs 等）、计算资源（GPU 型号 × 卡时）——多数 venue
    的 reproducibility checklist 会逐项核对，缺失会被 desk reject
- **附录/补充材料政策**：是否允许、是否计入页数上限 → 查询该 venue 条目的 `notes` 字段，
  不确定时按"计入正文页数"保守处理并提示用户核实官方 CFP
- **LaTeX venue**（IEEE/ACM/NeurIPS 类，`notes` 字段标注需要 LaTeX 模板）：本 skill 只
  产出 Markdown 草稿；完成后提示用户下载官方 LaTeX 模板自行排版——**不生成 .docx**，
  `manuscript-export` 对此类 venue 不适用
- **Double-blind 匿名化**（`notes` 字段标注需要匿名投稿时）：
  - `title-page.md` 省略作者姓名、单位、致谢
  - 正文中对自己既往工作的引用改写为第三人称（"we previously showed..." →
    "prior work [X] showed..."），不暴露作者身份
  - Methods 中不出现可识别身份的仓库链接、机构专有数据集名称或内部项目代号
  - 明确标注"本稿件已按目标 venue 的匿名化要求处理"，写入 title-page.md 或
    supplementary 说明

**Output Structure**:

```
manuscript/
├── title-page.md          ← 匿名投稿时省略作者/单位信息
├── abstract.md
├── introduction.md         ← 末尾含 Contributions 列表
├── related-work.md         ← 独立成节
├── methods.md               ← 含 Experiments / 可复现性小节
├── results.md
├── discussion.md            ← 含 Conclusion（或按 venue 拆出 conclusion.md）
└── references.md
```

#### C. Narrative Review

**Writing Order**: Outline（确定 3-5 个主题板块）→ Thematic Sections → Introduction →
Discussion / Future Directions → Conclusion → Abstract

**Section Rules**:

- **Introduction (3-4 段)**: 主题背景 → 为什么需要这篇综述 → 综述范围和目的
- **Thematic Sections (3-5 个)**: 每个主题一个 section，内部按逻辑组织（不按时间/作者
  排列）。每个 section 末尾有小结（1-2 句）
- **Discussion / Current Challenges**: 综合各主题板块的交叉发现 → 当前挑战
- **Future Directions**: 基于 gap 提出研究方向。每个方向需有依据
- **Conclusion (1-2 段)**: 凝练全文核心要点，**不引入新信息**
- **Abstract**: 非结构化，150-300 字，概括范围 + 主要发现 + 结论

**Output Structure**:

```
manuscript/
├── title-page.md
├── abstract.md
├── introduction.md
├── section-1-[theme].md      ← 按主题命名
├── section-2-[theme].md
├── section-3-[theme].md
├── section-4-[theme].md      ← 可选
├── discussion.md              ← 含 Current Challenges + Future Directions
├── conclusion.md
└── references.md
```

#### D. Systematic Review / Meta-Analysis

**Writing Order**: Methods（最客观：检索策略、筛选标准、偏倚评估方法）→ Results（PRISMA
流程图 → 纳入研究特征 → 偏倚评估 → 综合结果）→ Introduction（已有综述的不足 → 本综述的
目的）→ Discussion（主要发现 → 证据质量 → 局限性 → 启示）→ Abstract（结构化）→ Title
（Systematic Review 必须含 "systematic review"）

**Section Rules（Systematic Review，必须详细）**:

- Protocol and Registration（注册号）
- Eligibility Criteria（PICO 或等效框架）
- Information Sources（数据库列表 + 检索日期）
- Search Strategy（完整检索式，附 Appendix）
- Study Selection Process（双人独立筛选 + 分歧解决）
- Data Extraction（提取变量列表）
- Risk of Bias Assessment（工具：RoB 2 / NOS / ROBINS-I 等）
- Synthesis Methods（叙述性综合 / 定量合并）
- Certainty of Evidence（GRADE，如适用）

**Results**: Study Selection → **PRISMA Flow Diagram（必须）**；Study Characteristics →
纳入研究汇总表；Risk of Bias → 偏倚风险汇总图；Synthesis Results → 按结局分组报告

**Meta-Analysis 在此基础上，Methods 和 Results 额外包含**：

- Methods 增加：Effect Measure（OR/RR/HR/MD/SMD）、Heterogeneity Assessment（I²、
  Cochran Q、τ²）、Model Selection（Random vs Fixed-effects + 理由）、Subgroup Analysis
  （预先指定）、Sensitivity Analysis（leave-one-out）、Publication Bias（Funnel plot +
  Egger's/Begg's test）、Software（R meta/metafor、RevMan、Stata metan 等）
- Results 增加：**Forest Plot（必须）**、Heterogeneity（I²/p/τ²）、Subgroup Forest
  Plots、**Funnel Plot**、Sensitivity Analysis Results、GRADE Evidence Table（推荐）

**Network Meta-Analysis（NMA，Meta-Analysis 的扩展，用于同时比较 3 个及以上处理/方法/
干预时）**：

| 维度 | 标准 Meta-Analysis | Network Meta-Analysis |
|------|-------------------|-------------------|
| 比较 | 两两直接比较（A vs B） | 多处理网络（A vs B vs C vs D） |
| 数据 | 直接证据 | 直接 + 间接证据 |
| 核心图表 | Forest plot | **Network plot** + Forest plot + **League table** |
| 排序 | 无 | **SUCRA / P-score / Mean rank** |
| 一致性 | N/A | **全局一致性 + 局部一致性检验** |
| 模型 | 频率学派为主 | 频率学派（如 `netmeta`）或贝叶斯（如 `gemtc`/JAGS） |
| 报告规范 | PRISMA 2020 | **PRISMA-NMA extension** |

NMA 的 Methods 增加：Network Geometry、Statistical Model（频率学派 vs 贝叶斯 + 理由）、
Transitivity Assumption（可传递性假设——NMA 的核心假设）、Consistency Assessment（全局
Design-by-Treatment + 局部 Node-Splitting）、Ranking Method；Results 增加：**Network
Plot（必须）**、**League Table（必须）**、Consistency Results、**SUCRA/Rankogram**、
Comparison-Adjusted Funnel Plot。有不一致时需做 Sensitivity analysis 排除不一致回路。

**Discussion**: 主要发现 → 与已有综述对比 → 证据质量（GRADE）→ 局限性 → 临床/研究启示

**Output Structure**:

```
manuscript/
├── title-page.md
├── abstract.md
├── introduction.md
├── methods.md
├── results.md
├── discussion.md
├── conclusion.md
├── references.md
├── supplementary.md
│   ├── appendix-search-strategy.md
│   ├── appendix-excluded-studies.md
│   └── appendix-rob-details.md
└── prisma-checklist.md
```

#### E. Scoping Review

**Section Rules**:

- **Methods**: 框架声明（如 Arksey & O'Malley / JBI）→ PCC（Population, Concept,
  Context）→ 检索 → 筛选 → Data Charting（不是 "extraction"）→ **不做偏倚评估**
- **Results**: PRISMA-ScR Flow Diagram → Study Characteristics → **Evidence Mapping**
  （表格/概念图/气泡图展示"什么被研究了、什么没有"）

**Output Structure**:

```
manuscript/
├── title-page.md
├── abstract.md
├── introduction.md
├── methods.md
├── results.md              ← 含 Evidence Map
├── discussion.md
├── conclusion.md
├── references.md
└── prisma-scr-checklist.md
```

#### F. Mini-Review

**结构最简洁**：

```
Title
Abstract (非结构化, 100-200 words)
Introduction (1-2 段: 主题意义 + 本文目的)
[2-3 Focused Sections] (聚焦讨论一个窄主题)
Conclusion / Outlook (1 段)
References (≤30-50)
```

**注意**：不需要系统检索，不需要 PRISMA，通常是领域专家受邀撰写。字数控制在 2000-3000 词。

## Output

| 文件 | 说明 |
|------|------|
| `manuscript/` 目录下各章节 .md 文件 | 具体文件清单见 Step 5 各类型的 Output Structure |
| `manuscript_tables.xlsx`（可选） | `results-summary.md` 中的表格导出为 Excel 格式 |

**Markdown 输出（默认）**：所有章节以 Markdown 格式生成，便于版本控制和协作编辑。

**.docx 导出（投稿用）**：写作完成后 → 调用 `manuscript-export` skill 自动导出（LaTeX
venue 除外，见 Step 5.B）。

**.xlsx 导出（数据表格）**：

```python
import pandas as pd
with pd.ExcelWriter('manuscript_tables.xlsx', engine='openpyxl') as writer:
    table1.to_excel(writer, sheet_name='Table 1', index=False)
    table2.to_excel(writer, sheet_name='Table 2', index=False)
```

**依赖安装：** `pip install openpyxl`

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "先写 Introduction" | Methods/Experiments 最容易（有数据的类型）；Outline 最先做（综述） |
| "Results 里解释一下结果" | Results 只放数据，解释留给 Discussion |
| "Discussion 补充几个新分析" | 禁止引入 Results 没有的数据 |
| "Abstract 最后随便改改" | Abstract 是审稿人最先读的，必须精心写 |
| "用 significantly 强调重要性" | 在论文里 significantly 只能指统计学显著 |
| "结论可以写得激进一点" | 结论不能超出数据/证据支持的范围 |
| "综述按时间顺序排列文献" | 必须按主题组织，揭示 gap 和趋势 |
| "综述就是列文献" | 必须综合分析，而不是逐篇罗列 |
| "Systematic Review 不需要注册" | 系统综述注册是 PRISMA 2020 的要求 |
| "Scoping Review 需要偏倚评估" | Scoping Review 明确不做质量评价 |
| "Meta 分析用 Fixed-effects 就行" | 必须报告异质性，I²>50% 通常用 Random-effects |
| "没有数据就不能开始写论文" | Methods 和 Introduction 不依赖数据，可以先写 |
| "会议论文页数超一点没关系" | 页数是硬限制，超限直接 desk reject，必须先精简再投 |
| "会议论文 Related Work 放进 Introduction 就行" | 多数 venue 明确要求独立成节，混入会被要求返修 |
| "LaTeX venue 也导出 .docx 投稿" | LaTeX venue 必须用官方模板排版，`manuscript-export` 不生成对应 .docx |
| "双盲投稿保留致谢和机构信息没关系" | Double-blind 要求下暴露身份信息会被 desk reject，必须先匿名化 |
| "ai-cs 论文不用写 GPU/超参数" | 多数 ai-cs venue 的 reproducibility checklist 要求，缺失是常见的 desk reject 原因 |

## Convergence

当以下条件全部满足时完成：

1. 所有章节均已完成（按 Step 5 对应类型的 Output Structure）
2. 所有图表已在正文引用
3. 参考文献完整，且每条均已通过 `academic-search` 的 `verify_citation` 验证
4. 语言规范检查通过（Step 4 语言规范）
5. 占位符标记（`<!-- PLACEHOLDER -->` / `[TBD]` / `[TODO]` / `[pending]`）已清零
6. 字数/页数在目标 venue 限制内（按 Step 3 加载的 `venue-templates.yaml` 条目核对）
7. venue 特殊要求已满足（如 Key Points box、Research in Context panel、LaTeX 模板提示、
   double-blind 匿名化）
8. 综述类：对应 PRISMA / PRISMA-ScR Checklist 已完成（如适用）
9. 会议论文：Contributions 列表已在 Introduction 末尾列出，Related Work 已独立成节

## Red Flags — STOP

- 在 Results 中没有的数字出现在 Discussion / Abstract → 停，禁止引入未分析的数据
- 虚构数据、结果或参考文献 → 绝对禁止，立即停止
- 引用未经 `academic-search` 验证就写入正式 References → 停，先验证或标记
  `[CITATION NEEDED]`
- Systematic Review / Meta-Analysis 没有系统综述注册号 → 停，先注册（PRISMA 2020 要求）
- 缺少必须的前置文件（按类型见 Step 2）就开始写对应章节 → 停，先补齐
- "significantly" 用于非统计学语境 / "prove" 表述 → 停，改为规范措辞
- 会议论文超出 venue 页数硬限制仍继续写新内容 → 停，先精简已有章节
- Double-blind venue 下正文/title-page 出现作者、单位、致谢或可识别身份信息 → 停，先匿名化

## 衔接规则

### 强制衔接

- 完成后 → 建议触发 `manuscript-export`（.docx 导出；LaTeX venue 除外，见 Step 5.B）
- 导出后 → **必须**触发 `pre-submission-verification`（不可跳过）

### 前置依赖（按类型拆分，见 Step 2）

**核心原则：** 可以在没有 `results-summary.md` 的情况下先写 Methods 和 Introduction。

### 可选衔接

- 撰写 Introduction / Related Work 时需要构建检索式 → 调用 `academic-search` 的
  `search_papers`（多源检索）
- 引用需要验证真实性（防幻觉）→ 调用 `academic-search` 的 `verify_citation`
- References 需要格式化/导出 EndNote、Zotero、BibTeX → 调用 `citation-export` skill
- 需要数据表格 → 导出 `manuscript_tables.xlsx`（使用 openpyxl）
- 需要切换或确认目标 venue → `venue-selection`
