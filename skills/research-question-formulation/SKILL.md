---
name: research-question-formulation
description: Use when a user has a vague research idea and needs to define a clear question and hypothesis. Triggers on "我想研究..."、"这个课题怎么样"、"帮我想想选题"、"研究方向"、"科学问题".
---

# Research Question Formulation

## Overview

不允许在科学问题不明确的情况下开始任何分析或写作。用户说"帮我分析数据"时，先问清研究问题。

## When to Use

- 用户有模糊的研究想法
- 需要从观察或实践中提炼科学问题（如临床观察、实验现象、系统/模型的异常行为）
- "帮我分析数据"但没有明确假设

## When NOT to Use

- 已有明确的研究框架（变量关系 / PICO / PIRD）和假设 → 直接进 `study-design`
- 纯技术问题（如何做某种统计）→ `data-analysis-planning`

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：无——仅按 `domains` 数组的取值（是否含 `medical`/`ai-cs`）切换下方 Round 1 的框架分支，不需要读取任何领域包文件

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/<所需文件>`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow: Socratic Questioning

每轮不超过 2-3 个问题，逐步收敛：

### Round 1: 研究框架（两轨）

**通用轨（默认，任何学科都适用）— 变量-关系-语境框架：**
- **自变量**（Independent Variable）— 你操纵/关注的变量是什么？
- **因变量**（Dependent Variable）— 你要测量的结果/结局是什么？
- **调节变量**（Moderating Variable）— 什么因素可能改变这个关系的强弱或方向？
- **预期关系** — 你预期自变量如何影响因变量？方向和大致幅度？
- **适用范围** — 这个关系在什么条件/对象/场景下成立？边界在哪？

**医学轨（`domains` 含 `medical` 时使用，原 PICO/PIRD 内容保留为本轨分支）：**

**干预性研究 → 使用 PICO：**
- **P** (Population) — 研究对象？纳入/排除标准？
- **I** (Intervention/Exposure) — 干预/暴露因素？
- **C** (Comparison) — 对照是什么？
- **O** (Outcome) — 主要结局指标？次要结局？

**AI 诊断准确性研究 → 使用 PIRD：**
- **P** (Population) — 目标患者群？
- **I** (Index test) — 被评估的诊断方法（如"深度学习分析术中超声"）？
- **R** (Reference standard) — 参考标准/金标准（如"术后病理"）？
- **D** (Diagnosis of interest) — 目标诊断（如"胶质瘤切除边界残留"）？

**判断标准：** 如果研究核心是"某种方法能否准确诊断/检测/分割某种疾病"→ 用 PIRD；如果研究核心是"某种干预是否改善结局"→ 用 PICO。

**ai-cs 轨（`domains` 含 `ai-cs` 时补充一句）：** benchmark 类问题必须在通用轨基础上明确三要素——**在什么任务分布上、比什么基线、用什么指标**——缺一不可，否则"自变量/因变量"过于抽象无法落地评估。

### Round 2: FINER
- **F** (Feasible) — 数据/样本可获得？资源够？
- **I** (Interesting) — 对领域有什么意义？
- **N** (Novel) — 跟已有研究的区别？
- **E** (Ethical) — 有无伦理问题？
- **R** (Relevant) — 对实践的指导意义？

### Round 3: Hypothesis
- 零假设和备择假设
- 预期结果
- 如果结果不符预期的可能解释

## Output

生成 `research-question.md`：科学问题（一句话）→ 框架分解（通用轨：自变量/因变量/调节变量/预期关系/适用范围；医学轨：PICO / PIRD / PECO，按研究类型选用；ai-cs 轨 benchmark 问题另注明任务分布/基线/指标）→ 研究假设（H0/H1）→ FINER 评分（1-5）→ 预期结果 → 潜在局限性

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "先跑数据看看有什么" | 没有假设的分析 = 数据钓鱼 |
| "研究问题太窄了不好发表" | 精确的问题远好于模糊的大问题 |
| "不需要对照组/对照条件" | 没有对照的框架不完整（通用轨缺"预期关系"的比较基准，医学轨缺 C 的 PICO 不完整） |
| "结局指标以后再定" | 事后选择结局 = 结果偏倚 |
| "FINER 评估不重要" | 可行性低的完美问题等于零 |

## Red Flags — STOP

- 用户说"先跑数据看看" / 没有假设就要分析 → STOP，先定义研究问题
- 框架要素缺失（通用轨缺自变量/因变量/预期关系，医学轨 PICO 缺 C 或 PIRD 缺 Reference standard）→ 继续追问，不要凑数
- 结局指标含糊或"以后再定" → STOP，事后选结局 = 结果偏倚
- 研究问题大而空（如"AI 在某领域的应用"）→ 收窄到可检验的具体问题
- 用错框架（干预性研究套 PIRD，诊断准确性研究套 PICO；或本该用医学轨却只用通用轨导致结局定义过粗）→ 重新判断研究类型
- ai-cs 域的 benchmark 问题缺任务分布/基线/指标三要素之一 → 继续追问

## Convergence

当以下 3 个条件**全部**满足时停止追问：
1. 研究框架要素全部明确——通用轨的自变量/因变量/调节变量/预期关系/适用范围无缺项；`domains` 含 `medical` 时，干预性研究用 **PICO** 四要素，诊断准确性研究用 **PIRD** 四要素（暴露/病因研究可用 **PECO**），按研究类型选对框架且无缺项；`domains` 含 `ai-cs` 的 benchmark 问题另需任务分布/基线/指标三要素齐全
2. 研究假设可以用统计语言表述
3. 用户确认问题定义准确

## 衔接规则

### 强制衔接（不可跳过）
- 完成后 → 建议 `literature-synthesis`（了解现状）或 `study-design`（设计研究，内置 type router 自动路由）

### 前置依赖（不满足则阻止）
- 无——本 skill 是流程起点，可独立运行

### 可选衔接
- `data-analysis-planning` 发现没有明确假设 → 触发本 skill
- `manuscript-writing` 发现没有 `research-question.md` → 触发本 skill
