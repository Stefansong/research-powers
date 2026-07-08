---
name: reporting-standards
description: Use when checking manuscript compliance with reporting guidelines before submission. Triggers on "检查规范"、"CONSORT"、"STROBE"、"PRISMA"、"checklist"、"报告规范"、"投稿前检查"、"DECIDE-AI"、"IDEAL".
---

# Reporting Standards

## Overview

逐条检查论文是否符合对应的报告规范。大多数期刊/会议（venue）要求随稿提交 checklist。

## When to Use

- 论文起草完成，准备投稿前
- 用户主动要求检查报告规范
- `manuscript-writing` 完成后（强制触发）

## When NOT to Use

- 论文仍在早期起草阶段（等各章节完成后再查）
- 选择研究设计阶段（→ 用 `study-design`）

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：`reporting-standards/standards-index.yaml`（每个领域包的规范索引，含可选的详细 checklist 文件）

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/reporting-standards/standards-index.yaml`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

### Step 1: 确定研究类型 → 匹配规范

按 Domain Routing 读取每个激活领域包的 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/reporting-standards/standards-index.yaml`，按研究类型查找对应规范。**多领域取并集**——同一篇稿件如果同时激活了 medical 和 ai-cs 两个域，两个包里全部适用的规范都要列出，不能因为规范来自不同包就漏掉（例：medical 域给出 TRIPOD+AI，ai-cs 域另给出 NeurIPS Reproducibility Checklist，两者都要检查）。

领域未覆盖某个规范 → 提示用户可按 `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 向对应领域包贡献该规范条目；在此之前，先按 Common Mistakes 中列出的核心规范名称人工核对官方发布的条目。

### Step 2: 加载完整 checklist

读取激活领域包 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/reporting-standards/` 目录中该规范对应的详细 checklist 文件（`standards-index.yaml` 各条目 `file` 字段所指）获取逐条检查项。若领域包只有 `standards-index.yaml` 里的概要条目、尚无详细 checklist 文件，退回该规范官方发布的条目列表人工核对，并提示用户可把详细 checklist 补进领域包。

### Step 3: 逐条检查

对每一条标记：
- ✅ 已满足（标注论文位置：页码/章节/段落）
- ⚠️ 部分满足（说明缺什么）
- ❌ 未满足（给出修改建议）
- N/A 不适用（说明原因）

### Step 4: 生成报告

输出两个文件：

1. **规范检查报告**（给作者）— 含完成度、逐条状态、修改建议
2. **投稿 checklist**（给期刊/会议）— 标注每条在论文中的页码/段落位置

## Output

| 文件 | 说明 |
|------|------|
| `reporting-standards-report.md` | 规范检查报告——完成度、逐条状态（✅/⚠️/❌/N/A）、修改建议 |
| `submission-checklist.md` | 投稿用 checklist——每条标注论文中的页码/段落位置 |

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "用 CONSORT 2010 就行" | 2025 已正式取代 2010，期刊要求新版（31 项编号、含子项共 34 行） |
| "报告规范投稿后再查" | 不合规直接 desk reject，返工成本是现在的 10 倍 |
| "STROBE 和 CONSORT 差不多" | 完全不同的规范，用错等于没用 |
| "AI 研究不需要临床报告规范" | CLAIM/DECIDE-AI/TRIPOD+AI 2024 专门为 AI 医学研究设计 |
| "Checklist 打勾就行" | 必须标注论文中的具体位置（页码/段落），否则编辑退回 |

## Convergence

当以下条件全部满足时完成：
1. 已确定正确的报告规范
2. 每个 checklist 条目都已标记状态
3. 0 个 Critical ❌ 项（如有则必须修复后重查）
4. 已生成格式化的 checklist 文件

## Red Flags — STOP

- 使用了 CONSORT 2010 → 必须换 CONSORT 2025
- 研究类型不确定 → 先确认再查，用错规范等于没查
- 用户要求跳过某些条目 → 不可以，每条必须标记（至少标 N/A）

## 衔接规则

### 前置依赖
- **必须**有基本完成的论文（至少 Methods + Results）

### 强制衔接
- 发现 ❌ 涉及方法描述 → **必须**回 `manuscript-writing` 修改
- 发现 ❌ 涉及统计 → **必须**回 `statistical-analysis` 补充
- 发现 ❌ 涉及图表 → **必须**回 `figure-generation` 补充
- 本 skill 完成后 → 结果传入 `pre-submission-verification` 的 Gate 1

### 可选衔接
- 研究类型/规范不确定 → 先回 `study-design` 确认设计
- 需把 checklist 随稿提交 → `submission-preparation` 一并打包
- AI 研究需配套规范 → 同时参照 CLAIM / DECIDE-AI / TRIPOD+AI（见激活领域包的 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/reporting-standards/standards-index.yaml`）
