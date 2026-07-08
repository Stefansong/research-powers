---
name: writing-rp-skills
description: Use when creating, testing, or improving a Research-Powers skill or domain pack. Triggers on "写新skill"、"创建技能"、"改进skill"、"贡献skill"、"贡献领域包".
---

# Writing RP Skills

## Overview

如何为 Research-Powers 创建高质量的研究方法论 skill 或领域包。
核心原则：如果你没看到 Claude 在没有这个 skill 时犯错，你就不知道 skill 应该教什么。

## When to Use

- 需要新增一个 skill，覆盖当前流程还未覆盖的能力
- 需要为新学科贡献领域包（medical / ai-cs / natural-science 三个既有包之外）
- 需要改进现有 skill 的触发条件或工作流

## When NOT to Use

- 只是要用某个已有 skill 完成研究任务 → 直接调用该 skill，不需要本 skill
- 只是给已有领域包补充规范条目而不新建包 → 直接编辑对应领域包文件（结构见 `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md`），不需要走本 skill 的完整流程

## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：无——本 skill 编写的是插件本身的结构规则，不依赖任何具体领域包的内容

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/<所需文件>`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包

## Workflow

### SKILL.md 规范

**唯一权威规则见 `${CLAUDE_PLUGIN_ROOT}/skills/_conventions.md`**——frontmatter 格式、必备章节及顺序、Domain Routing 标准块、路径规则（`${CLAUDE_PLUGIN_ROOT}/...`）、语言规则、核心机制全部以该文件为准。本文件不重复维护这些规则，只讲这些规则之外的编写方法：内容该放哪、如何测试、如何贡献。

### 内容分层

| 内容类型 | 放哪里 | 原因 |
|---------|--------|------|
| 推理逻辑、判断标准 | SKILL.md | Claude 每次都需要 |
| Checklist 完整条目 | references/*.yaml | 按需加载，节省上下文 |
| 决策树、指标表 | references/*.yaml | 同上 |
| 实验设计模板 | references/*.md | 同上 |
| 可复用的固定代码 | scripts/*.py | Claude 调用而非重写 |
| 特定学科的规范/模板/术语 | `domains/<id>/` 领域包 | 保持核心 skill 领域中立，见下节 |

### 贡献领域包

当某个学科的报告规范、投稿模板、伦理条目尚未被现有 3 个领域包（medical / ai-cs / natural-science）覆盖时，贡献一个新领域包，而不是把学科专属内容写进某个 skill 的正文——那样会破坏"核心 skill 领域中立、领域内容全部下沉到 `domains/`"的架构，且会让内容散落在多处难以维护。

完整的目录结构、4 个必需文件（`manifest.yaml` / `reporting-standards/standards-index.yaml` / `venue-templates.yaml` / `ethics.yaml`）、字段 schema 和贡献步骤，见 `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md`。

判断标准：
- 学科专属的报告规范 / 期刊或会议模板 / 伦理条目 → 领域包
- 跨学科通用的流程逻辑、判断标准 → skill 正文

## Output

新 skill：`skills/<name>/SKILL.md`（+ 可选 `references/`、`scripts/`）+ 对应 `commands/<name>.md`。新领域包：`domains/<id>/` 下 4 个必需文件。两者都必须通过 `python3 tools/check_consistency.py`。

## Common Mistakes

| 想法 | 现实 |
|------|------|
| "description 里把工作流步骤都写清楚，方便理解" | Claude 会按 description 抄近道跳过判断步骤，description 只写触发条件 |
| "这段医学/AI 专属内容先写进 skill 正文，以后再抽" | 以后大概率不会抽，会一直耦合下去；发现即抽成领域包 |
| "查阅型的完整 checklist 直接写在 SKILL.md 里更直观" | 会让 SKILL.md 过长，每次调用都占用上下文，应放 references/ |
| "衔接规则随便写几句就行" | 必须分强制/前置依赖/可选三级，否则下游 skill 不知道能不能跳过 |
| "新 skill 写完不用测试，逻辑看着没问题" | 必须至少做 1 次基线对比测试，否则不知道 skill 是否真的改变了 Claude 的行为 |

## Convergence

当以下条件全部满足时，新 skill / 领域包可以提交 PR：
1. Frontmatter、必备章节顺序、Domain Routing 标准块均符合 `${CLAUDE_PLUGIN_ROOT}/skills/_conventions.md`（skill）；或 4 个必需文件齐全且字段符合 schema（领域包）
2. 内容已按"内容分层"正确归位（SKILL.md / references/ / scripts/ / domains/）
3. 至少完成 1 次"测试方法"中的基线对比测试，且记录了行为变化
4. `python3 tools/check_consistency.py` 通过

## Red Flags — STOP

- description 总结了完整工作流 → STOP，重写为纯触发条件
- 学科专属内容（规范/模板/伦理条目）直接写进核心 skill 正文 → STOP，先建/改领域包
- 查阅型内容（checklist、决策树）堆在 SKILL.md 里 → STOP，移到 references/
- 新 skill 没有做过至少 1 次基线对比测试就提交 PR → STOP，先测试

## 衔接规则

### 强制衔接（不可跳过）
- 无——本 skill 是元层级工具，不在主研究 pipeline 上

### 前置依赖（不满足则阻止）
- 无

### 可选衔接
- 发现某个学科的内容反复出现在多个 skill 正文里 → 触发本 skill，抽成新领域包
- 用户想验证已写的 skill 是否真的有效 → 走"测试方法"一节的基线对比法

## 测试方法

1. 给出一个典型研究场景
2. **不加载 skill**（或不激活对应领域包）→ 观察 Claude 默认行为（基线）
3. **加载 skill**（激活对应领域包）→ 观察行为变化
4. 如果变化不显著 → 重写 skill / 领域包
5. 记录 Claude 的"借口"（Common Mistakes 的来源）

## 贡献流程

1. Fork research-powers 仓库
2. 在 `skills/` 下创建新目录，或在 `domains/` 下创建新领域包目录
3. Skill 按 `${CLAUDE_PLUGIN_ROOT}/skills/_conventions.md` 编写 SKILL.md；领域包按 `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 编写 4 个必需文件
4. 测试（至少 1 个场景）
5. 运行 `python3 tools/check_consistency.py` 确认通过
6. 提交 PR，说明：
   - 这个 skill/领域包解决什么问题
   - 没有它时 Claude 的典型错误（skill）或缺失的学科覆盖（领域包）
   - 有了它后的改善
