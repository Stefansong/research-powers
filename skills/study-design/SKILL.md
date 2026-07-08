---
name: study-design
description: Use when designing any research study protocol. Triggers on "研究设计"、"样本量"、"protocol"、"实验设计"、"benchmark 设计"、"仿真"、"RCT"、"观察性研究"、"定性"、"问卷"、"study design"、"sample size".
---

# Study Design

## Overview

所有类型研究的方案设计——实验、观察、计算基准/模型评测、仿真、定性、问卷调查。设计前必须先据 `${CLAUDE_PLUGIN_ROOT}/skills/study-design/references/design-typology.yaml` 判定研究类型：不同类型有完全不同的方法学、样本量/规模逻辑和报告规范。产出统一的 `study-protocol.md`，定稿前必须经用户明确确认（Hard Checkpoint）。

## When to Use

- 需要为任意类型研究（实验/观察/计算基准/仿真/定性/问卷）撰写方案时
- 需要判定研究类型、样本量/规模逻辑或核心报告规范时
- 审稿人/伦理委员会/期刊或会议要求补充正式 protocol 时

## When NOT to Use

- 还没有明确的研究问题 → 先做 `research-question-formulation`
- 已确定方案、要制定详细统计分析计划 → `data-analysis-planning`
- 要执行统计分析 → `statistical-analysis`
- 仅需检查某个报告规范条目 → `reporting-standards`

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`study-templates/`、`reporting-standards/`

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/study-templates/` 与 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/reporting-standards/`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

### Step 1: 判定研究类型

读取 `${CLAUDE_PLUGIN_ROOT}/skills/study-design/references/design-typology.yaml`，按其 `cues` 匹配研究问题的关键词，判定 6 类之一：`experimental` / `observational` / `computational-benchmark` / `simulation` / `qualitative` / `survey`。多个类型都命中（如"先做定性访谈再做问卷验证"的混合方法）→ 拆分主线，分别按各自类型走 Step 2-4，Output 合并为一份 `study-protocol.md`。不确定 → 向用户描述研究问题并请其确认类型，禁止自行猜测后直接定稿。

判定后按该类型的 `needs` 字段确定所需资源（领域模板 / 报告规范 / 样本量方法），逐项在下述 Step 2-4 中加载。

### Step 2: 逐类设计要点

按判定的类型，在下方对应小节撰写 protocol 的设计部分。

#### experimental — 实验研究（干预/对照）

适用：RCT、材料/工程对照实验、A/B test、细胞/动物/分子实验等一切"施加干预并设对照"的研究。

核心决策（不允许跳过）：
- **随机化单位**：个体 / 整群（cluster）/ 批次——必须说明随机化方法（随机数表/软件），并注明由谁执行、是否与实施分离
- **对照设置**：阴性对照（排除背景噪声）、阳性对照（验证系统可检出效应）、载体/安慰剂对照（排除介质效应）；按需增加同型对照、回补对照
- **盲法可行性**：分组/施加干预/结局评估三方是否可分离执行；不可双盲时至少做结局评估者盲法（如病理评分盲法、WB 先定量再查看分组）
- **主要终点**：唯一、预先定义、不可事后更换（更换 = outcome switching，学术不端）
- **重复设计**：独立重复单元（生物学重复/独立批次/独立运行）≥3，与同一样本多次测量（技术重复）严格区分计数——后者不计入 n

医学域细化（RCT 亚型路由：交叉/非劣效/适应性/平台/实效性/N-of-1 试验；动物实验 ARRIVE 2.0 与随机化/盲法细节；医疗器械 IDEAL 分期）→ `${CLAUDE_PLUGIN_ROOT}/domains/medical/study-templates/`

#### observational — 观察研究

适用：队列、病例对照（medical）、横断面调查、野外观测等"不施加干预、观察既有暴露-结局关系"的研究。

核心决策：
- **暴露/结局定义**：必须可操作化，避免测量偏倚
- **混杂控制**：匹配、分层、多变量调整、倾向性评分（PS/IPTW）——未调整的混杂 = 虚假关联
- **时间性**：前瞻性（时间顺序清楚）/ 回顾性（依赖既有记录质量）/ 横断面（只能看关联，不能推因果）——三者结论强度不同，protocol 中必须写明并匹配相应设计要点

医学域细化（队列/病例对照/真实世界研究目标试验模拟、注册研究数据完整性）→ `${CLAUDE_PLUGIN_ROOT}/domains/medical/study-templates/`

#### computational-benchmark — 计算基准 / 模型评测

适用：模型横评、数据集基准、ablation study、leaderboard 类研究。

**数据划分（按样本量分档，与 `data-analysis-planning` 共用同一表）：**

| 数据量 | 推荐方案 | 关键策略 |
|--------|---------|---------|
| n > 1000 | 标准 train/val/test (60/20/20) | 按患者级别划分 |
| n = 200-1000 | K-fold cross-validation (K=5) | 每折按患者划分，报告均值±SD |
| n = 50-200 | 迁移学习 + nested CV | 使用预训练权重（ImageNet/领域预训练）|
| n < 50 | **强警告**：深度学习样本不足；改用 leave-one-out CV 或经典 ML，外部验证为**强制**项 | 在 Limitations 中充分讨论 |

同一实体（患者/被试/文档来源）的所有样本必须在同一折/同一集合，禁止跨集合泄漏；报告每折性能和整体均值±SD。

**基线选择：** 至少含 1 个已发表 SOTA 基线 + 1 个简单基线（random/majority-class/最近邻等），公平对比条件（相同输入信息、相同计算预算）。

**指标族：** 按任务类型选择（分类不用 accuracy 单指标，类别不平衡时用 AUROC/AUPRC/F1；生成任务需人工评估或校准过的自动指标；检索/排序用 NDCG/MRR 等）；禁止只报告对模型有利的单一指标。

**多次运行/种子的统计检验：** 至少 3-5 个随机种子重复运行，报告均值±95% CI（不能只报点估计）；模型间比较用配对检验（bootstrap resampling、McNemar、DeLong 等，依任务类型选择），不能仅凭均值大小下结论。

**泄漏防护：** 训练/验证/测试集之间不得共享实体、模板、预训练数据；测试集禁止用于任何形式的调参或增强（TTA 除外需单独说明）；数据集若含公开基准，需检查预训练语料是否已"看过"测试集（contamination check）。

ai-cs 域细化（benchmark/ablation 具体模板）→ `${CLAUDE_PLUGIN_ROOT}/domains/ai-cs/study-templates/`

#### simulation — 仿真研究

适用：数值模拟、Monte Carlo、有限元/系统仿真、数字孪生类研究。

**模型假设与验证（V&V, Verification & Validation）：**
- **Verification**（模型是否正确求解了方程）：数值方法收敛性检查（网格/步长细化不再改变结果）、与解析解或已知基准问题对比
- **Validation**（模型是否代表真实系统）：与独立实测数据对齐，报告误差量级和来源（模型简化假设 vs 数值误差 vs 输入不确定性）

**参数扫描范围：** 预先定义扫描的参数集合及物理/合理取值范围，说明范围选择依据（文献值/实测范围/工程规范），禁止事后扩大范围只为凑出"预期"结果。

**敏感性分析：** 至少做一种全局或局部敏感性分析（One-at-a-time 或 Sobol/方差分解等）识别关键输入参数；报告输出对各参数扰动的敏感度排序。

**与实测对齐：** 有可比实测数据时必须做校准/验证并报告残差；无实测数据时须在 Limitations 中说明仅为理论探索，结论不可直接外推到真实系统。

**规模/收敛判定：** Monte Carlo 类需报告随机种子、重复次数及收敛判据（如运行均值随迭代次数趋于稳定、置信区间宽度低于预设阈值即停止）；确定性仿真需报告网格/时间步收敛性检验结果。

domain 细化（工程/材料/环境等领域特有的仿真模板与校准数据）→ 按激活域读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/study-templates/`

#### qualitative — 定性研究

适用：访谈、焦点组、案例研究、扎根理论、现象学等探索"为什么/如何"的研究。定性研究是独立的方法论体系，不是"没有数字的定量研究"。

核心决策：
- **抽样策略**：目的性抽样（最大变异/同质/极端案例/理论抽样等），**禁止随机抽样**
- **饱和判定**：样本量由信息饱和决定而非 power analysis；必须在方案中说明饱和评估方式
- **编码框架**：主题分析/扎根理论编码/框架分析等，至少双人独立编码 + 一致性检验（Cohen's kappa）
- **反思性（Reflexivity）**：声明认识论立场（建构主义/后实证主义/批判理论/实用主义），说明研究者立场对数据解释的潜在影响

domain 细化（COREQ/SRQR 条目、访谈提纲模板）→ `${CLAUDE_PLUGIN_ROOT}/domains/<d>/study-templates/`

#### survey — 问卷/量表

适用：横断面问卷（KAP）、量表开发验证、Delphi 共识、用户研究。

核心决策：
- **抽样框**：明确目标总体与抽样框覆盖范围，报告应答率并在 <60% 时讨论选择偏倚
- **量表信效度**：新编或翻译量表须有内容效度（专家评审 I-CVI/S-CVI）、结构效度（EFA/CFA，EFA 条目数 x 5-10、CFA ≥200 人）、内部一致性（Cronbach's α）等证据，翻译量表须回译并在目标人群重新验证
- **样本量**：横断面用比例/均值公式计算（见 Step 3）；EFA/CFA 用独立样本，不可同一份数据既做 EFA 又做 CFA
- **无应答处理**：预先规划提醒策略和缺失应答的处理方式（不可事后随意剔除）

domain 细化（量表条目库、Delphi 共识标准模板）→ `${CLAUDE_PLUGIN_ROOT}/domains/<d>/study-templates/`

### Step 3: 样本量 / 规模（Sample Size / Scale）

按类型选择方法，**必须**在最终定稿前与用户确认关键参数来源：

- **experimental / observational / survey**：调用 `${CLAUDE_PLUGIN_ROOT}/skills/statistical-analysis/scripts/power_analysis.py`（`two_groups`/`proportion`/`diagnostic`/`survival`/`correlation`）或 G*Power；**必须确认效应量来源（前期研究/文献 meta 值/最小临床意义差异）、α、β、脱落率（dropout）**——四项缺一不可，不可用"经验上够了"代替计算
- **computational-benchmark**：无传统意义上的 power analysis；**n = 运行次数 × 种子数**，报告均值±95% CI；数据集规模另按 Step 2 的 4-band 表确定
- **simulation**：规模由 Step 2 的收敛判据决定（迭代次数/网格密度），而非样本量公式
- **qualitative**：**禁止用 power analysis 决定样本量**——用信息饱和判断，常见范围访谈 12-30 人、焦点组 3-6 组

### Step 4: 撰写 `study-protocol.md`

统一大纲（各类型共用，按 Step 2 对应类型填充设计要点小节）：

1. 研究概要（研究问题、研究类型、假设）
2. 研究对象/数据（纳入排除标准 或 数据集来源与规模）
3. 样本量/规模计算（MANDATORY，见 Step 3，须写明依据）
4. 变量/指标定义（自变量、因变量、协变量 或 任务/评测维度、基线、指标族）
5. 设计要点（Step 2 对应类型小节的核心决策——对照/混杂/数据划分/V&V/抽样/信效度等）
6. 数据收集/分析计划概要（详细 SAP → `data-analysis-planning`；执行工具 → `data-collection-tools`）
7. 伦理合规（涉及人/动物/敏感数据 → `research-ethics`；不涉及则注明"不适用"及理由）
8. 报告规范（按 Domain Routing 匹配的 `reporting-standards/standards-index.yaml` 条目，或 → `reporting-standards` skill 详查）

### Step 5: Hard Checkpoint — 用户确认

`study-protocol.md` 生成后，**必须**向用户完整展示方案并获得明确确认，才能进入下一步（`data-collection-tools` / `data-analysis-planning`）。**未经用户确认的 protocol 不得进入下一 skill**——这是全类型通用的强制关卡，不因研究类型或"看起来很简单"而豁免。

审批报告格式：

```
--------------------------------------------
研究方案审批 (Hard Checkpoint)

生成文件：study-protocol.md

方案摘要：
  - 研究类型：[experimental / observational / computational-benchmark / simulation / qualitative / survey]
  - 研究对象/数据：[纳入标准 或 数据集规模概要]
  - 样本量/规模：N=[X]（依据：[效应量来源/饱和/公式/运行×种子/收敛判据]）
  - 主要终点/主要评测指标：[名称 + 定义]
  - 对照/比较/基线：[设定]
  - 预计周期：[数据收集/实验/仿真运行时间]

需要用户确认：
  1. 研究类型判定是否正确？
  2. 样本量/规模是否可行？
  3. 研究对象/数据集纳入范围是否合理？
  4. 主要终点/主要指标是否是你最关心的？
  5. 是否需要伦理审查？
  6. 是否需要预注册？（干预性研究/系统性 benchmark 声明 → 建议）

确认后，研究方案将锁定。后续偏差需在 analysis-log.md 中记录理由。
--------------------------------------------
请审阅上述方案，确认后回复"确认"以继续。如需修改请告诉我具体调整内容。
```

## Output

| 文件 | 说明 |
|------|------|
| `study-protocol.md` | 唯一协议产物，覆盖全部 6 类型（不再按类型拆分为独立文件名） |

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "先收数据/先跑实验再写 protocol" | 先定稿 protocol 再收集数据/运行实验才可信，事后补的 protocol 不能防 HARKing |
| "benchmark 也不用先定协议，跑完看结果再定指标就行" | benchmark 也要预先定评测协议（基线、指标族、划分、种子数），跑完再补 = 事后选指标，等同 p-hacking |
| "样本量够大应该没问题" | 必须做正式 power analysis 或给出饱和/收敛判据，不可凭感觉 |
| "混杂因素不用特别考虑" | 未调整的混杂 = 虚假关联（observational 类型尤其致命） |
| "技术重复也算 n" | 独立重复单元才计入 n，技术重复不计 |
| "仿真模型验证跳过，直接出结果" | 没有 V&V 的仿真结果不可信，必须报告验证/校准过程 |
| "定性研究样本量越大越好" | 定性追求深度不是广度，饱和是唯一停止标准 |

## Convergence

当以下条件全部满足时完成：
1. 研究类型已按 `design-typology.yaml` 判定且用户认可
2. 样本量/规模计算（或饱和/收敛判据）有明确依据
3. 该类型的核心设计决策（对照/混杂/数据划分/V&V/抽样/信效度）已在 protocol 中写明
4. 主要终点/主要评测指标有明确定义，且不可再事后更换
5. `study-protocol.md` 已生成，各节完整
6. **Hard Checkpoint：用户已审阅并明确确认研究方案**——未确认不得进入下一 skill

## Red Flags — STOP

- **禁止虚构数据或结果**
- **禁止事后更换主要终点/主要评测指标**（outcome switching = 学术不端）
- **禁止跳过 Hard Checkpoint 直接推进到 data-collection-tools/data-analysis-planning**
- **qualitative：禁止用 power analysis 决定样本量** —— 用信息饱和
- **qualitative：禁止随机抽样** —— 用目的性抽样
- **computational-benchmark：禁止训练/测试集实体级泄漏**，禁止只报点估计而不报 CI/统计检验
- **simulation：禁止跳过 V&V 直接采信仿真结果**

## 衔接规则

### 强制衔接
- 涉及人体/患者/动物/敏感数据 → **提醒**用户检查伦理合规（`research-ethics`），不强制阻断流程
- computational-benchmark / 涉及模型评估 → **必须**在方案确认后触发 `reporting-standards` 检查对应领域包规范（如 medical 域 TRIPOD+AI/CLAIM/DECIDE-AI，ai-cs 域可复现性 checklist）
- `study-protocol.md` 用户确认后 → **必须**传递给 `data-collection-tools`（生成执行工具）与 `data-analysis-planning`（制定 SAP）

### 前置依赖
- **必须**有明确的研究问题（`research-question-formulation`）
- **推荐**已有初步文献综述（`literature-synthesis`）

### 可选衔接
- 用户确认方案后 → 传递给 `venue-selection`（早期选刊/选会）
- 混合方法（定性+定量）→ 定量主线路由回 experimental/observational，定性主线路由 qualitative，两份设计要点合并进同一份 `study-protocol.md`
- 问卷开发前需要探索性理解 → 先走 qualitative 收集条目，再回 survey 做验证
- 涉及组学等领域特有分析方法 → `data-analysis-planning` 读取激活领域包 `study-templates/`
