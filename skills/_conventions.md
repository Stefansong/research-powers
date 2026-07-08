# Research-Powers Skill 编写约定

本文件不是 skill，是 21 个 skill 共同遵守的约定。守卫 `tools/check_consistency.py` 强制其中的机器可查项。

## 1. Frontmatter

```yaml
---
name: <与目录名完全一致的 kebab-case>
description: Use when [触发条件]. Triggers on "[中文触发词]"、"[英文触发词]".
---
```

- description ≤200 字符，绝不总结工作流。

## 2. 必备章节（顺序固定）

Overview / When to Use / When NOT to Use / **Domain Routing** / Workflow / Output / Common Mistakes(表格≥3行) / Convergence / Red Flags — STOP / 衔接规则(### 强制衔接 / ### 前置依赖 / ### 可选衔接)

## 3. Domain Routing 标准块（逐字复制，替换 <角括号> 部分）

```markdown
## Domain Routing

读取 `.rp-user-profile.json` 的 `domains` 数组（缺失则先问用户，写回 profile）。
本 skill 需要的领域内容：<列出本 skill 用到的领域包文件，如 reporting-standards/、venue-templates.yaml、ethics.yaml、study-templates/>

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/<上一行列出的具体文件路径>`
- **多领域取并集**（例：medical+ai-cs 的稿件要同时满足两个包的规范）
- 领域未覆盖 → 使用本 skill Workflow 中的通用指引，并提示用户可按
  `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md` 贡献新领域包
```

## 4. 路径规则

- 引用插件内任何文件（脚本/领域包/参考资料）一律 `${CLAUDE_PLUGIN_ROOT}/...`。
- skill 自己的 references/ 也写全路径：`${CLAUDE_PLUGIN_ROOT}/skills/<本skill>/references/x.yaml`。

## 5. 语言

正文中文；输出产物（协议/稿件/报告模板）英文；触发词中英双语。

## 6. 核心机制（沿用 MRP，已验证）

1% Rule；Read-before-acting；Checkpoint 报告格式；Hard Checkpoints
（protocol / SAP / venue / pre-submission）；Fast-track 模式；`.rp-state.json` 状态机。
