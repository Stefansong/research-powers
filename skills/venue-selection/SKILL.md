---
name: venue-selection
description: Use when choosing a target journal or conference as a manuscript nears completion. Triggers on "投哪个期刊"、"投哪个会议"、"选刊"、"选会"、"venue"、"impact factor"、"CORE ranking"、"deadline"、"投稿目标".
---

# Venue Selection

## Overview

选对 venue（期刊或会议）是投稿成功的第一步。投错 venue = desk reject + 浪费数月；会议还多一层风险——**错过截稿日期 = 直接等下一届（通常一整年）**，比期刊被拒的代价更不可逆。在研究设计阶段就应初步确定目标 venue，写作阶段按其规范调整。

本 skill 是期刊/会议双轨评估：同一套加权打分与三级 cascade 策略同时适用于两类 venue，但会议额外增加截稿日期硬过滤、CORE/CCF 等级、录用率、OpenReview 政策、camera-ready 页数等维度。展示哪一轨（期刊列/会议列/两者）由激活领域包 `manifest.yaml` 的 `venue_types` 决定——例如 medical+ai-cs 双领域用户会同时看到期刊候选（如 npj Digital Medicine）与会议候选（如 MICCAI/NeurIPS）。

## When to Use

- 用户完成 `study-design` 后 → **建议触发**（早期选 venue，指导后续写作格式）
- 用户完成 `manuscript-writing` 后 → **强制触发**（最终确认投稿目标）
- 用户问"投哪个期刊"、"投哪个会议"、"影响因子多少"、"CORE/CCF 什么等级"、"截稿日期还有多久"

## When NOT to Use

- 研究问题尚未明确 → 先 `research-question-formulation`
- 纯写作格式问题（已知目标 venue）→ `manuscript-writing`

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`venue-templates.yaml`（候选 venue 库）+ `manifest.yaml` 的 `venue_types` 字段（决定该域展示期刊列/会议列/两者）

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml` 与 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/manifest.yaml`，取其 `venue_types` 字段判定该域应展示期刊 / 会议 / 两者的候选列
- **多领域取并集**（例：medical+ai-cs 的用户同时得到两个包的期刊/会议候选，参见 Overview 的示例）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

### Step 1: 研究画像分析

从已有的 `research-question.md`、`study-protocol.md` 和论文草稿中提取：

- **研究类型**：RCT / 队列 / AI / 基础 / 综述 / 会议论文（对齐 `study-design` 的 6 类研究类型）
- **学科领域**：主学科 + 交叉学科
- **创新程度**：颠覆性发现 / 增量改进 / 方法创新 / 验证性研究
- **规模级别**：样本量（临床/基础）或数据集与算力规模（AI/CS）
- **转化性/贡献类型**：直接改变实践 / 间接影响 / 基础机制 / 理论或方法贡献
- **时间约束**：是否有毕业/基金结题/抢发等截止压力，论文预计定稿时间

### Step 2: 候选 venue 收集

按 Domain Routing 读取每个激活领域的 `venue-templates.yaml`：
- 该域 `venue_types` 含 `journal` → 收入其中 `type: journal` 条目
- 该域 `venue_types` 含 `conference` → 收入其中 `type: conference` 条目
- 多领域取并集，去重后进入 Step 3

### Step 3: 会议截稿日期硬过滤（Deadline Gate，会议专属，最高优先级）

**此步骤先于打分执行，且仅对会议候选生效**——截稿日期是时间约束，不是匹配度可以弥补的：错过截稿就要等下一届 CFP，期刊没有这个硬窗口（可全年投稿）。

对每个会议候选，确认其下一个可投稿的 CFP 截稿日期（`venue-templates.yaml` 的 `notes` 字段，缺失则触发 Step 6b 自动采集）：

- 截稿日期已过且下一届 CFP 未公布 → 从本轮候选剔除，标注"待下届 CFP"
- 距截稿 < 2 周且论文尚未定稿 → 标记 ⚠️ 时间风险，向用户确认是否仍要冲刺，或改推荐更晚截稿的候选
- 通过过滤的会议候选，其剩余窗口天数记录下来，供 Step 4 的 Timeline Match 评分使用

### Step 4: Venue 匹配评分（加权 45 分制，MRP v6.2.2 校正值，不可更改）

为每个候选 venue 评估 5 个维度（每项 1-5 分），期刊与会议按各自语义评估：

| 维度 | 权重 | 期刊评估内容 | 会议评估内容 |
|------|------|------|------|
| **Scope Match** | ×3 | Aims & Scope 是否涵盖本研究主题 | CFP 议题（topics of interest）是否涵盖本研究主题 |
| **Impact Match** | ×2 | 论文质量是否匹配期刊 Impact Factor 和接收标准 | 论文质量是否匹配会议 CORE/CCF 等级（A\*/A/B/C）和历史录用率 |
| **Audience Match** | ×2 | 期刊读者是否是本研究的目标受众 | 会议社区/参会人群是否是本研究的目标受众 |
| **Format Match** | ×1 | 论文类型（original article/letter/brief communication）是否被接受 | 论文轨道（full paper/short paper/workshop/demo）是否被接受 |
| **Timeline Match** | ×1 | 期刊审稿速度是否满足时间需求 | Step 3 过滤后剩余截稿窗口是否可行（含 rebuttal/camera-ready 周期） |

**总分 = Scope×3 + Impact×2 + Audience×2 + Format×1 + Timeline×1**（加权满分 45 分）

> 满分推导：5×3 + 5×2 + 5×2 + 5×1 + 5×1 = 15 + 10 + 10 + 5 + 5 = **45**

### Step 5: 三级 Cascade 推荐排序

对通过 Step 3 过滤（会议）与 Step 4 打分的全部候选（期刊+会议混合或分列，按 `venue_types`），生成 3 梯队推荐：

| 梯队 | 策略 | 匹配分（满分 45） |
|------|------|--------|
| **Tier 1: Reach** | 冲刺高影响因子期刊 / 高 CORE 等级会议 | ≥36 |
| **Tier 2: Target** | 最匹配的 venue（推荐首投） | ≥29 |
| **Tier 3: Safety** | 接收率高、审稿快 / 截稿窗口宽松 | ≥22 |

每个梯队推荐 1-2 个候选，共 3-6 个候选（期刊/会议按 `venue_types` 分别或混合列出）。

### Step 6: 投稿规格提取

为 Top 3 候选分别提取，期刊与会议字段不同：

**期刊字段：**
- [ ] 字数限制（正文 / 摘要 / Running title）
- [ ] 参考文献上限和格式
- [ ] 图表数量限制、结构化摘要 vs 非结构化
- [ ] Supplementary materials 政策、Open access 选项和费用（APC）
- [ ] 投稿系统类型（ScholarOne / EditorialManager / 其他）
- [ ] 是否需要临床试验注册号 / Data availability statement / ORCID
- [ ] 特殊要求（如 Reporting Summary）

**会议字段：**
- [ ] CFP 关键日期（摘要/全文提交、rebuttal 窗口、录用通知、**camera-ready 截止**）
- [ ] Camera-ready 页数上限（含附录是否单独计页）
- [ ] CORE/CCF 等级、历史录用率
- [ ] 匿名政策（single-blind / double-blind）与 **OpenReview** 政策（评审记录是否公开、rebuttal 期规则）
- [ ] 论文轨道（full/short/workshop/demo）与格式模板（LaTeX 模板、页边距）
- [ ] Artifact/代码提交政策、可复现性 checklist（NeurIPS/ICLR 类常见）
- [ ] 投稿系统（OpenReview / CMT / 其他）

### Step 6b: Unknown Venue Auto-Collection（未知 venue 信息自动采集）

当推荐的候选不在 `venue-templates.yaml` 中时（如新会议、新创刊期刊），执行以下自动采集流程：

```
1. WebSearch("[venue 名] instructions for authors" 或 "[venue 名] call for papers deadline")
   → 期刊：定位 "Instructions for Authors" 页面
   → 会议：定位官网 CFP 页面（重点抓取截稿日期，可能有多轮/多 track）

2. 提取关键字段:
   期刊: journal / publisher / IF_approx / word_limit / abstract / references /
        figures / sections / special / system / apc / review_time
   会议: conference / core_ccf_rank / acceptance_rate_approx / submission_deadline /
        rebuttal_window / camera_ready_deadline / camera_ready_pages /
        double_blind / openreview_or_system / tracks

3. 格式化为 YAML 条目（type: journal 或 type: conference），
   追加到 ${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml（如用户同意永久保存）
   或仅在当前 venue-selection-report.md 中记录（临时使用）

4. 向用户确认采集的信息是否准确，尤其是会议截稿日期——采集失败或信息不完整时
   标注"[未确认，需手动核对官网 CFP]"，禁止凭猜测填入日期
```

**触发条件：** Step 2-5 过程中，候选 ID 不在 `venue-templates.yaml` 中时自动触发。

## Output

生成 `venue-selection-report.md`（按激活领域 `venue_types` 决定含期刊表 / 会议表 / 两者）：

```markdown
# Venue Selection Report

**Research:** [标题]
**Date:** [日期]
**Research Type:** [RCT/Cohort/AI/Conference Paper/...]

## Research Profile
- Innovation level: [颠覆性/增量/验证性]
- Scale: [n=X 或 数据集/算力规模]
- Translatability/Contribution: [高/中/低 或 理论/方法贡献]
- Timeline constraint: [毕业/基金/抢发 — 预计定稿日期]

## Recommended Journals   <!-- venue_types 含 journal 时生成 -->

### Tier 1 — Reach
| Journal | IF | Acceptance Rate | Review Time | Score |
|---------|---:|----------------:|------------:|------:|
| [期刊1] | X.X | ~X% | X months | XX/45 |

### Tier 2 — Target (recommended first submission)
| Journal | IF | Acceptance Rate | Review Time | Score |
|---------|---:|----------------:|------------:|------:|
| [期刊2] | X.X | ~X% | X months | XX/45 |

### Tier 3 — Safety
| Journal | IF | Acceptance Rate | Review Time | Score |
|---------|---:|----------------:|------------:|------:|
| [期刊3] | X.X | ~X% | X months | XX/45 |

## Recommended Conferences   <!-- venue_types 含 conference 时生成 -->

### Tier 1 — Reach
| Conference | CORE/CCF | Acceptance Rate | Next Deadline | Camera-ready Pages | OpenReview/Blind | Score |
|------------|:--------:|----------------:|---------------|:-------------------:|:----------------:|------:|
| [会议1] | A\* | ~X% | YYYY-MM-DD | X pp | double-blind / OpenReview | XX/45 |

### Tier 2 — Target (recommended first submission)
| Conference | CORE/CCF | Acceptance Rate | Next Deadline | Camera-ready Pages | OpenReview/Blind | Score |
|------------|:--------:|----------------:|---------------|:-------------------:|:----------------:|------:|
| [会议2] | A | ~X% | YYYY-MM-DD | X pp | double-blind / OpenReview | XX/45 |

### Tier 3 — Safety
| Conference | CORE/CCF | Acceptance Rate | Next Deadline | Camera-ready Pages | OpenReview/Blind | Score |
|------------|:--------:|----------------:|---------------|:-------------------:|:----------------:|------:|
| [会议3] | B | ~X% | YYYY-MM-DD | X pp | double-blind / OpenReview | XX/45 |

## Submission Specs (Top 3)

### [venue 名]
- (期刊) Word limit / Abstract / References / Figures / System / APC
- (会议) Submission & camera-ready deadlines / Page limit / Blind policy / Track / Artifact policy

## Cascade Strategy
- 被 Tier 2 拒稿 → 改投 [Tier 3 venue]，需要的改动：[字数/格式/重点调整]
- Tier 2 会议截稿日期错过 → 改投 [截稿更晚的 Tier 3 会议] 或转投 [同梯队期刊候选]
```

### Hard Checkpoint — 用户确认目标 venue

`venue-selection-report.md` 生成后，**必须**向用户完整展示推荐并获得明确确认，才能进入下一步（`manuscript-writing` / `submission-preparation`）。**未经用户确认的目标 venue 不得进入下一 skill**——venue 决定了后续写作格式和投稿规格，与 `study-protocol.md`/`analysis-plan.md`/`submission-readiness-report.md` 同为不可跳过的 Hard Checkpoint。

审批报告格式：

```
--------------------------------------------
Venue 确认 (Hard Checkpoint)

生成文件：venue-selection-report.md

推荐摘要：
  - Tier 1 (Reach)：[venue 名]（期刊/会议）— 分数 XX/45
  - Tier 2 (Target，推荐首投)：[venue 名]（期刊/会议）— 分数 XX/45
  - Tier 3 (Safety)：[venue 名]（期刊/会议）— 分数 XX/45
  - 会议候选下一个可投稿截稿日期：[YYYY-MM-DD]（如适用，含 rebuttal/camera-ready 周期）

需要用户确认：
  1. Tier 2 首投目标是否认可？
  2. 会议候选的截稿日期是否可行（论文能否按时定稿）？
  3. Cascade 策略（被拒或错过截稿后改投方案）是否认可？

确认后，目标 venue 将锁定，后续写作格式与投稿规格按此 venue 执行。
--------------------------------------------
请审阅上述推荐，确认后回复"确认"以继续。如需修改请告诉我具体调整内容（如更换候选、调整梯队）。
```

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "先投 Nature/Lancet 试试" | 浪费 3-6 个月，除非创新程度真的够 |
| "影响因子越高越好" | Scope 不匹配的高 IF 期刊 = 100% desk reject |
| "写完再选 venue" | 应该设计阶段就初选，按目标 venue 格式写作 |
| "AI 会议先综合评分排序，截稿日期到时候再看" | **AI 会议选择先看 deadline 再看匹配度**——截稿是硬约束，错过就要等下一届（通常一整年），匹配度再高也没用；期刊没有这个硬窗口，可全年投稿 |
| "这个领域没有好期刊/会议" | 几乎所有领域都有 Q1 期刊或 CORE A 级会议，需要扩展搜索 |
| "开放获取都是水刊" | Nature Communications、PLOS Medicine 都是 OA 顶刊 |
| "CORE/CCF 等级不重要，能中就行" | 等级影响同行认可度和后续基金/答辩评审，需按用户目标（毕业/评职称/抢发）权衡梯队 |

## Convergence

当以下条件满足时完成：
1. 至少 3 个候选 venue（期刊/会议，或两者，按 `venue_types`）已按 45 分制评分排序
2. 若含会议候选，已完成 Step 3 截稿日期硬过滤，Top 3 中的会议截稿窗口可行
3. Top 1 venue 的投稿规格已完整提取
4. Cascade 策略已制定（被拒或错过截稿后改投方案）
5. **Hard Checkpoint：用户已明确确认目标 venue**——未确认不得进入下一 skill

## Red Flags — STOP

- 用户选择的 venue Scope/CFP 议题完全不匹配 → 警告，建议替代
- 论文质量与期刊 IF/会议 CORE 等级差距过大（>3 分 IF 差距或降 2 个 CORE 等级）→ 建议降梯队
- 掠夺性期刊（predatory journal）→ 强烈警告，推荐 Beall's List 检查
- 会议候选截稿日期已过或论文明显无法按时定稿仍被采纳而不提示 → STOP，先确认可行性或改投下届/其他候选
- 双盲/OpenReview 会议要求匿名，用户稿件已暴露作者身份线索 → 提醒，衔接 `submission-preparation` 的匿名化检查

## 衔接规则

### 强制衔接
- **Hard Checkpoint**：用户确认目标 venue 前，不得进入下一 skill
- 完成后 → 将 venue 规格传递给 `manuscript-writing`（格式适配，含会议轨的 Related Work/页数/匿名化）
- 完成后 → 将 venue 规格传递给 `pre-submission-verification` Gate 6（形式检查）

### 前置依赖
- **推荐**已有 `research-question.md`（至少明确研究类型和领域）
- **推荐**已有 `study-protocol.md` 或论文初稿

### 可选衔接
- `study-design` 完成后 → 建议触发（早期选 venue）
- `manuscript-writing` 完成后 → 强制触发（最终确认）
- 被拒或错过会议截稿后 → 触发 `submission-preparation`（按 Cascade Strategy 改投新 venue，重写 Cover Letter）
