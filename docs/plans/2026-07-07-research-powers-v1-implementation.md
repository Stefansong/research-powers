# Research-Powers v1.0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 MRP v6.2.3 泛化为全领域科研方法论插件 research-powers v1.0（21 skills + 3 领域包 + 四源文献 MCP + evals/CI），发布到 GitHub `Stefansong/research-powers`。

**Architecture:** 核心+领域包（spec §2）：21 个领域中立 skill 只含流程逻辑；医学/AI-CS/自然科学内容全部下沉到 `domains/<id>/` 纯数据包，运行时按 `.rp-user-profile.json` 的 `domains[]` 路由（多领域取并集）。自带 `research-search` MCP server（PubMed E-utilities / arXiv / CrossRef / Semantic Scholar），在 plugin.json 声明式注册。

**Tech Stack:** Claude Code plugin（SKILL.md + commands + hooks）、Python 3.10+（MCP server：`mcp` SDK + `requests`；工具脚本 stdlib+pyyaml）、pytest + responses（HTTP 层测试）、GitHub Actions。

**Spec:** `docs/specs/2026-07-07-research-powers-v1-design.md`（本计划的唯一需求来源）
**MRP 源仓库（只读，绝不修改）:** `/Users/stefan/Desktop/medical-research-powers/med-research-powers-main`（下文简称 `$MRP`）

## Global Constraints

- 工作目录：`/Users/stefan/Desktop/research-powers`（已 git init，含 spec 首提交 f44365b；git identity 已配置）
- **MRP 仓库全程只读**——只 copy，绝不 edit（spec §6 迁移原则）
- 版本单源：`1.0.0` 只硬编码在 `.claude-plugin/plugin.json` 与 `marketplace.json`；hook 用 `$0` 推导插件根后从 plugin.json 动态读取，README/docs 中的版本号由守卫校验一致
- 所有 SKILL.md 中引用插件内脚本/文件必须写 `${CLAUDE_PLUGIN_ROOT}/...`（守卫强制）
- SKILL.md frontmatter：`name` == 目录名；`description` 以 "Use when" 开头、含中文触发词、≤200 字符、不总结工作流（沿用 MRP writing-mrp-skills 规则）
- SKILL.md 正文结构（每个 skill 必备节）：Overview / When to Use / When NOT to Use / Domain Routing / Workflow / Output / Common Mistakes(≥3) / Convergence / Red Flags — STOP / 衔接规则(强制/前置依赖/可选 三级)
- 语言：SKILL.md 正文中文、产物模板英文（沿用 MRP 风格）；README 双语两文件
- Python 依赖：mcp-server 仅 `mcp` + `requests`（版本锁定上限）；**禁止 lxml**（spec §4.4）；tools/ 仅 stdlib + pyyaml（缺 pyyaml 时降级警告）
- MCP 测试**不得 mock URL 编码层**：用 `responses` 在 HTTP 边界断言真实 query string（spec §4.4）
- 提交规范：conventional commits（feat:/fix:/docs:/test:/chore:），每 task 至少一次提交
- 计数目标（M5 严格校验）：21 skills / 21 commands / 3 domains；medical 包 41 规范 + 234 venue
- 状态文件命名：`.rp-state.json` / `.rp-user-profile.json`（profile 含 `"domains": ["medical", ...]` 数组）

**MRP 20 skill → RP 21 skill 映射与改动级别（spec §3，各 task 反复引用）：**

| RP skill | MRP 源目录 | 级别 |
|---|---|---|
| using-research-powers | using-med-research-powers | 重写 |
| revision-response | revision-response | 极轻 |
| team-collaboration | team-collaboration | 极轻 |
| data-analysis-planning | data-analysis-planning | 轻改 |
| statistical-analysis | statistical-analysis | 轻改 |
| figure-generation | figure-generation | 轻改 |
| manuscript-export | manuscript-export | 轻改 |
| peer-review-simulation | peer-review-simulation | 轻改 |
| pre-submission-verification | pre-submission-verification | 轻改 |
| research-question-formulation | research-question-formulation | 中改 |
| literature-synthesis | literature-synthesis | 中改 |
| data-collection-tools | data-collection-tools | 中改 |
| reporting-standards | reporting-standards | 中改 |
| submission-preparation | submission-preparation | 中改 |
| writing-rp-skills | writing-mrp-skills | 中改 |
| academic-search | pubmed-search | 重写 |
| study-design | study-design | 重写 |
| manuscript-writing | manuscript-writing | 重写 |
| venue-selection | journal-selection | 重写 |
| research-ethics | research-ethics | 重写 |
| citation-export | —（新增） | 新建 |

---

# Milestone 1 — 骨架（Tasks 1–6）

验收：插件目录结构完整、manifests/hook/守卫/CI 就位，`python3 tools/check_consistency.py` 通过（宽松模式），本地可 `/plugin install`。

### Task 1: 仓库脚手架

**Files:**
- Create: `.gitignore`, `LICENSE`, `CHANGELOG.md`
- Create（空目录占位）: `skills/`, `commands/`, `domains/`, `mcp-server/`, `evals/`, `hooks/`, `tools/`, `docs/`

**Interfaces:**
- Produces: 仓库目录约定，后续所有 task 的路径基础

- [ ] **Step 1: 写 .gitignore（完整内容）**

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
.eggs/
.pytest_cache/
.venv/

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo

# Backups / scratch
*.bak
*.bak.*
*.orig

# RP local state (never committed)
/.rp-state.json
/.rp-user-profile.json

# Generated outputs (root-level only)
/research-question.md
/analysis-plan.md
/study-protocol.md
/venue-selection-report.md
/submission-readiness-report.md
/peer-review-simulation-report.md
/revision-tracking.md
/search-strategy.md
/results-summary.md

# Node
node_modules/
```

- [ ] **Step 2: 写 LICENSE（MIT）**

从 `$MRP/LICENSE` 复制，把版权行改为 `Copyright (c) 2026 BTCH Uro AI Lab`：

```bash
cp "$MRP/LICENSE" LICENSE
# 编辑首行版权为: Copyright (c) 2026 BTCH Uro AI Lab
```

- [ ] **Step 3: 写 CHANGELOG.md 骨架**

```markdown
# Changelog

## v1.0.0 (unreleased)

Initial release. All-domain research methodology framework generalized from
Med-Research-Powers v6.2.3 (which continues independently for medical-only use).

- 21 domain-neutral skills + 21 slash commands (/rp:*)
- 3 domain packs: medical (ported from MRP), ai-cs, natural-science
- Bundled `research-search` MCP server: PubMed + arXiv + CrossRef + Semantic Scholar
- Citation export (.ris / .bib / .enw)
- Per-skill evals, consistency guard, full CI
```

- [ ] **Step 4: 建目录并放 .gitkeep**

```bash
mkdir -p skills commands domains mcp-server evals hooks tools docs/plans docs/specs
touch skills/.gitkeep commands/.gitkeep domains/.gitkeep mcp-server/.gitkeep evals/.gitkeep hooks/.gitkeep tools/.gitkeep
```

- [ ] **Step 5: 验证 + 提交**

```bash
ls -la && git add -A && git commit -m "chore: repository scaffold (gitignore, LICENSE, changelog, dirs)"
```

### Task 2: 插件 manifests

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `.claude-plugin/marketplace.json`

**Interfaces:**
- Produces: 插件名 `research-powers`、版本单源 `1.0.0`、hook 注册、`mcpServers.research-search` 注册（Task 24 的 server.py 路径已预先声明，M4 完成前 MCP 启动失败不影响插件其余功能——Claude Code 对启动失败的 MCP server 仅记日志）

- [ ] **Step 1: 写 plugin.json（完整内容）**

```json
{
  "name": "research-powers",
  "description": "All-domain research methodology framework — 21 skills covering the full research pipeline (question → literature → design → data → analysis → figures → manuscript → submission) with domain packs (medical / ai-cs / natural-science), a bundled 4-source literature MCP server (PubMed, arXiv, CrossRef, Semantic Scholar), citation export (.ris/.bib/.enw), 6-gate pre-submission verification, and per-skill evals.",
  "version": "1.0.0",
  "author": { "name": "BTCH Uro AI Lab" },
  "license": "MIT",
  "homepage": "https://github.com/Stefansong/research-powers",
  "repository": "https://github.com/Stefansong/research-powers",
  "keywords": ["research", "methodology", "academic-writing", "literature-search", "statistics", "figures", "manuscript", "peer-review", "reporting-standards", "arxiv", "pubmed", "crossref", "semantic-scholar", "domain-packs", "citation-export"],
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|clear|compact",
        "hooks": [
          { "type": "command", "command": "${CLAUDE_PLUGIN_ROOT}/hooks/session-start.sh" }
        ]
      }
    ]
  },
  "mcpServers": {
    "research-search": {
      "command": "python3",
      "args": ["${CLAUDE_PLUGIN_ROOT}/mcp-server/server.py"]
    }
  }
}
```

- [ ] **Step 2: 写 marketplace.json（完整内容，含展示元数据——spec v1 范围④）**

```json
{
  "name": "research-powers",
  "owner": { "name": "Stefansong", "email": "stefan@btch-uro-ai-lab.com" },
  "metadata": {
    "description": "All-domain research methodology framework: 21 skills, 3 domain packs, 4-source literature MCP, 6-gate verification",
    "version": "1.0.0"
  },
  "plugins": [
    {
      "name": "research-powers",
      "source": "./",
      "description": "From hypothesis to publication in any research field. 21 skills with domain packs (medical / AI-CS / natural science), bundled PubMed+arXiv+CrossRef+Semantic Scholar MCP search, citation export to EndNote/Zotero/BibTeX, hard checkpoints and 6-gate pre-submission verification.",
      "version": "1.0.0",
      "author": { "name": "BTCH Uro AI Lab" },
      "homepage": "https://github.com/Stefansong/research-powers",
      "repository": "https://github.com/Stefansong/research-powers",
      "license": "MIT",
      "keywords": ["research", "methodology", "academic", "literature", "statistics", "manuscript", "peer-review", "domain-packs"],
      "category": "research",
      "tags": ["research", "science", "publication", "methodology", "medical", "ai", "natural-science"],
      "interface": {
        "displayName": "Research-Powers",
        "shortDescription": "All-domain research methodology: 21 skills + domain packs + literature MCP",
        "defaultPrompt": [
          "帮我把这个想法变成可检验的研究问题",
          "Design a benchmark study for my model",
          "检查我的稿件是否符合投稿规范"
        ],
        "brandColor": "#0F766E"
      },
      "strict": false
    }
  ]
}
```

- [ ] **Step 3: 验证 JSON 合法 + 提交**

```bash
python3 -c "import json; json.load(open('.claude-plugin/plugin.json')); json.load(open('.claude-plugin/marketplace.json')); print('JSON OK')"
git add .claude-plugin && git commit -m "feat: plugin manifests with declarative hook + mcpServers registration"
```

### Task 3: SessionStart hook

**Files:**
- Create: `hooks/session-start.sh`（可执行）

**Interfaces:**
- Consumes: `.claude-plugin/plugin.json`（动态读版本——不硬编码，杜绝 MRP v6.2.2 的版本漂移 bug 类别）
- Produces: 会话注入协议：项目状态（`.rp-state.json`）、用户画像与领域（`.rp-user-profile.json`）、路由表、核心规则

- [ ] **Step 1: 写 hooks/session-start.sh（完整内容）**

```bash
#!/bin/sh
# Research-Powers — session-start hook
# Fires on: startup, clear, compact

PLUGIN_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RP_VERSION="$(python3 -c "import json;print(json.load(open('$PLUGIN_ROOT/.claude-plugin/plugin.json'))['version'])" 2>/dev/null || echo "unknown")"

echo "<session-start-hook>"
echo "<EXTREMELY_IMPORTANT>"
echo "You have Research-Powers (RP) v$RP_VERSION — all-domain research methodology framework."
echo "**Before ANY research-related task, check if a RP skill applies (1% Rule).**"

# ── Project state ─────────────────────────────────────────────────────────────
if [ -f "./.rp-state.json" ]; then
    echo ""
    echo "### Current Project State:"
    cat "./.rp-state.json"
    echo ""
    echo "Based on the state above, identify the current stage and tell the user the recommended next step. Do NOT show the full routing table."
fi

# ── User profile & active domains ─────────────────────────────────────────────
if [ -f "./.rp-user-profile.json" ]; then
    echo ""
    echo "### User Profile (note the domains array — it selects domain packs):"
    cat "./.rp-user-profile.json"
else
    echo ""
    echo "### ACTION REQUIRED: No .rp-user-profile.json found."
    echo "Before running the first skill, ask the user these questions (one at a time):"
    echo "1. Research domains? (multi-select: medical / ai-cs / natural-science / other)"
    echo "2. Role? (PI / PhD / engineer / postdoc / other)"
    echo "3. Venues you usually target? (journals and/or conferences)"
    echo "4. Familiar statistical/analysis methods?"
    echo "5. Preferred analysis tool? (Python / R / MATLAB / SPSS / other)"
    echo "Save answers to .rp-user-profile.json with a \"domains\" array before proceeding."
fi

# ── Environment check ─────────────────────────────────────────────────────────
python3 -c "import docx" 2>/dev/null || echo "⚠️  python-docx not installed — manuscript-export unavailable (pip install python-docx)"

# ── Routing table: only for new projects ──────────────────────────────────────
if [ ! -f "./.rp-state.json" ]; then
    cat <<'ROUTING'

## Quick routing

| User intent | Skill |
|-------------|-------|
| 模糊想法 / "我想研究..." | research-question-formulation |
| 查文献 / 综述 / research gap | literature-synthesis |
| 检索论文 / 引用验证 / DOI/PMID/arXiv | academic-search |
| 研究设计 / 样本量 / benchmark / protocol | study-design (统一入口) |
| 数据收集工具 / 标注表 / 问卷 / 爬虫 | data-collection-tools |
| 分析数据 / 统计方法 | data-analysis-planning → statistical-analysis |
| 画图 / Figure / 可视化 | figure-generation |
| 写论文 / manuscript | manuscript-writing |
| 导出Word / 排版 | manuscript-export |
| 导出参考文献 / EndNote / Zotero / BibTeX | citation-export |
| 规范 / checklist / 报告标准 | reporting-standards |
| 模拟审稿 / reviewer | peer-review-simulation |
| 修稿 / 审稿意见 | revision-response |
| 伦理 / IRB / 数据许可 / dual-use | research-ethics |
| 投哪儿 / 选期刊 / 选会议 | venue-selection |
| cover letter / 投稿系统 / OpenReview | submission-preparation |
| 并行协作 / agent team | team-collaboration |
| 写完了 / 可以投了 | **pre-submission-verification (MANDATORY — 6-Gate)** |
ROUTING
fi

# ── Core rules (always) ───────────────────────────────────────────────────────
cat <<'RULES'

## Rules
1. **1% Rule** — even 1% chance → invoke the skill
2. **Read before acting** — read full SKILL.md, not just the description
3. **Domain Routing** — read the user's domains[] and load matching domain packs under ${CLAUDE_PLUGIN_ROOT}/domains/; multiple domains = union of requirements
4. **Never skip pre-submission-verification** before declaring a manuscript complete
5. **Checkpoint** — report after each skill; ask before next step; no silent transitions
6. **Hard Checkpoints** — study protocol / SAP / target venue / pre-submission: explicit user confirmation required
RULES
echo "</EXTREMELY_IMPORTANT>"
echo "</session-start-hook>"
```

- [ ] **Step 2: 置可执行 + 冒烟测试**

```bash
chmod +x hooks/session-start.sh
./hooks/session-start.sh | head -8
```

Expected: 输出以 `<session-start-hook>` 开头且含 `v1.0.0`（从 plugin.json 动态读出）。

- [ ] **Step 3: 提交**

```bash
git add hooks/ && git commit -m "feat: session-start hook with dynamic version + domains-aware profile protocol"
```

### Task 4: 领域路由约定与领域包 schema

**Files:**
- Create: `skills/_conventions.md`
- Create: `domains/_schema.md`

**Interfaces:**
- Produces: ①「Domain Routing 标准块」——M2 全部 21 个 skill 逐字复制插入自己的 SKILL.md；②领域包目录 schema——Task 5 守卫与 M3 三个包据此校验

- [ ] **Step 1: 写 skills/_conventions.md（完整内容）**

````markdown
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

- 对每个激活领域 `<d>`，读取 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/<所需文件>`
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
````

- [ ] **Step 2: 写 domains/_schema.md（完整内容）**

````markdown
# 领域包结构约定（Domain Pack Schema）

每个领域包 `domains/<id>/` 必须包含（守卫强制）：

```
domains/<id>/
├── manifest.yaml                                  # 必需
├── reporting-standards/standards-index.yaml       # 必需（详细 checklist 可为同目录附加 yaml）
├── venue-templates.yaml                           # 必需
├── ethics.yaml                                    # 必需
└── study-templates/                               # 可选
```

## manifest.yaml 字段

```yaml
id: medical                       # == 目录名
name: 医学研究 / Medical Research
literature_sources: [pubmed, crossref, semanticscholar]   # research-search MCP 源优先级序
venue_types: [journal]            # journal | conference 的子集
ethics_level: strict              # strict | standard | minimal
default_standards_index: reporting-standards/standards-index.yaml
```

## venue-templates.yaml 条目 schema

```yaml
templates:
  - id: kebab-case-venue-id
    venue: Exact Venue Name
    type: journal            # journal | conference
    field: subfield tag
    word_limit: 4500         # 数字或 "no limit"
    abstract: "structured, 350 words"
    references: 50           # 数字上限或 "no limit"
    sections: [introduction, methods, results, discussion]
    notes: "特殊要求（reporting summary / rebuttal 政策 / LaTeX 模板等）"
defaults:
  fallback_family: standard  # 未匹配时 manuscript-export 用的格式家族
```

## reporting-standards/standards-index.yaml 条目 schema

```yaml
standards:
  - id: consort-2025
    name: CONSORT 2025
    items: 34
    for: "适用研究类型（一句话）"
    file: consort-2025.yaml   # 可选：详细 checklist 文件
```

## ethics.yaml 顶层键

`human_subjects` / `animal` / `data_privacy_licensing` / `ai_dual_use` / `biosafety_field`
每键为条目列表：`{item, requirement, applies_when}`。

## 贡献新领域包

1. 复制本 schema 建目录；2. 四个必需文件填实内容（venue ≥10 条、标准 ≥3 条）；
3. `python3 tools/check_consistency.py` 通过；4. 在 README 领域表加一行。
````

- [ ] **Step 3: 提交**

```bash
git add skills/_conventions.md domains/_schema.md
git commit -m "feat: skill conventions (domain-routing block) + domain pack schema"
```

### Task 5: 一致性守卫

**Files:**
- Create: `tools/check_consistency.py`

**Interfaces:**
- Consumes: `domains/_schema.md` 的结构约定（硬编码为校验逻辑）
- Produces: CLI `python3 tools/check_consistency.py [--strict]`；exit 0=通过。宽松模式：基础设施缺失（无 skills/无 README/无 evals）仅告警；`--strict`（M5 起 CI 使用）：告警即失败

- [ ] **Step 1: 写 tools/check_consistency.py（完整代码）**

```python
#!/usr/bin/env python3
"""Research-Powers repository consistency guard.

Checks (lenient by default; --strict turns warnings into errors):
  1. version single-source: plugin.json vs marketplace.json (+ README/docs if present)
  2. counts: skills == commands; documented counts match disk (if README present)
  3. SKILL.md frontmatter: name == dir, description <= 200 chars, starts with "Use when"
  4. ${CLAUDE_PLUGIN_ROOT} guard: plugin-file references in SKILL.md must be anchored
  5. domain pack schema: manifest.yaml + 3 required files, manifest fields valid
  6. evals coverage: evals/<skill>/evals.json for every skill, schema-valid
Run from repo root: python3 tools/check_consistency.py [--strict]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRICT = "--strict" in sys.argv
errors, warnings = [], []

def err(m): errors.append(m)
def warn(m): (errors if STRICT else warnings).append(m)

try:
    import yaml
    HAVE_YAML = True
except ImportError:
    HAVE_YAML = False
    warn("pyyaml not installed — YAML checks skipped (pip install pyyaml)")

def load_yaml(p):
    if not HAVE_YAML: return None
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception as e:
        err(f"invalid YAML {p.relative_to(ROOT)}: {e}"); return None

# ── 1. version ───────────────────────────────────────────────────────────────
plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
VERSION = plugin["version"]
mp = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
for v in [mp["metadata"]["version"]] + [p["version"] for p in mp["plugins"]]:
    if v != VERSION:
        err(f"marketplace.json version {v!r} != plugin.json {VERSION!r}")
VER_RE = re.compile(r"\bv(\d+\.\d+\.\d+)\b")
BARE_VER_RE = re.compile(r"\b(\d+\.\d+\.\d+)\b")
VERSION_CONTEXT_RE = re.compile(r"version|版本", re.I)
for doc in ["README.md", "README_CN.md", "install.sh", "docs/USER-MANUAL.md", "docs/architecture.md"]:
    p = ROOT / doc
    if not p.exists():
        warn(f"{doc} missing (required at release)"); continue
    strays = set()
    for line in p.read_text(encoding="utf-8").splitlines():
        strays |= {s for s in VER_RE.findall(line) if s != VERSION}
        if VERSION_CONTEXT_RE.search(line):
            strays |= {s for s in BARE_VER_RE.findall(line) if s != VERSION}
    if strays:
        err(f"{doc}: stray version(s) {sorted(strays)} != {VERSION}")

# ── 2 & 3. skills / commands / frontmatter ───────────────────────────────────
skill_dirs = sorted(d for d in (ROOT / "skills").iterdir()
                    if d.is_dir() and (d / "SKILL.md").exists())
commands = sorted((ROOT / "commands").glob("*.md"))
n_skills, n_commands = len(skill_dirs), len(commands)
if n_skills == 0 and n_commands == 0:
    warn("no skills yet")
elif n_skills != n_commands:
    err(f"skills ({n_skills}) != commands ({n_commands})")

FM = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
for d in skill_dirs:
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    m = FM.match(text)
    if not m:
        err(f"{d.name}/SKILL.md: missing frontmatter"); continue
    fm = m.group(1)
    name = re.search(r"^name:\s*(\S+)", fm, re.M)
    desc = re.search(r"^description:\s*(.+)", fm, re.M)
    if not name or name.group(1) != d.name:
        err(f"{d.name}/SKILL.md: frontmatter name != directory name")
    if not desc:
        err(f"{d.name}/SKILL.md: missing description")
    else:
        dv = desc.group(1).strip()
        if len(dv) > 200: err(f"{d.name}: description {len(dv)} chars > 200")
        if not dv.startswith("Use when"): err(f"{d.name}: description must start with 'Use when'")
    # 4. plugin-root anchoring: any reference to plugin files must be anchored
    for i, line in enumerate(text.splitlines(), 1):
        line = re.sub(r"\$\{CLAUDE_PLUGIN_ROOT\}[^\s`'\")\]]*", "", line)
        if re.search(r"(?<![\w$/{])(scripts|references|domains|mcp-server)/[\w./-]+\.(py|yaml|yml|md|json|csv)", line):
            err(f"{d.name}/SKILL.md:{i}: plugin file referenced without ${{CLAUDE_PLUGIN_ROOT}}")

# ── counts documented vs disk ────────────────────────────────────────────────
readme = ROOT / "README.md"
if readme.exists() and n_skills:
    txt = readme.read_text(encoding="utf-8")
    m = re.search(r"(\d+)\s+skills", txt, re.I)
    if m and int(m.group(1)) != n_skills:
        err(f"README claims {m.group(1)} skills, disk has {n_skills}")

# ── 5. domain packs ──────────────────────────────────────────────────────────
domain_dirs = sorted(d for d in (ROOT / "domains").iterdir()
                     if d.is_dir() and not d.name.startswith("_"))
if not domain_dirs:
    warn("no domain packs yet")
REQUIRED = ["manifest.yaml", "reporting-standards/standards-index.yaml",
            "venue-templates.yaml", "ethics.yaml"]
VALID_SOURCES = {"pubmed", "arxiv", "crossref", "semanticscholar"}
for d in domain_dirs:
    for req in REQUIRED:
        if not (d / req).exists():
            err(f"domains/{d.name}: missing required {req}")
    man = load_yaml(d / "manifest.yaml") if (d / "manifest.yaml").exists() else None
    if man:
        if man.get("id") != d.name:
            err(f"domains/{d.name}/manifest.yaml: id != directory name")
        bad = set(man.get("literature_sources", [])) - VALID_SOURCES
        if bad: err(f"domains/{d.name}: unknown literature_sources {sorted(bad)}")
        if man.get("ethics_level") not in {"strict", "standard", "minimal"}:
            err(f"domains/{d.name}: ethics_level must be strict|standard|minimal")
    vt = load_yaml(d / "venue-templates.yaml") if (d / "venue-templates.yaml").exists() else None
    if vt is not None and not (isinstance(vt, dict) and isinstance(vt.get("templates"), list)):
        err(f"domains/{d.name}/venue-templates.yaml: must have top-level 'templates' list")
    si_p = d / "reporting-standards/standards-index.yaml"
    si = load_yaml(si_p) if si_p.exists() else None
    if si is not None and not (isinstance(si, dict) and isinstance(si.get("standards"), list)):
        err(f"domains/{d.name}: standards-index.yaml must have top-level 'standards' list")

# ── 6. evals ─────────────────────────────────────────────────────────────────
for d in skill_dirs:
    ep = ROOT / "evals" / d.name / "evals.json"
    if not ep.exists():
        warn(f"evals missing for skill {d.name}"); continue
    try:
        data = json.loads(ep.read_text(encoding="utf-8"))
        cases = data.get("cases", [])
        if not cases:
            raise ValueError("empty cases")
        for c in cases:
            for k in ("scenario", "input", "expected_behaviors", "forbidden_behaviors"):
                if k not in c:
                    raise ValueError(f"case missing key {k}")
    except Exception as e:
        err(f"evals/{d.name}/evals.json invalid: {e}")

# ── report ───────────────────────────────────────────────────────────────────
for w in warnings: print(f"⚠️  {w}")
if errors:
    print(f"❌ consistency FAILED ({len(errors)}):")
    for e in errors: print(f"   - {e}")
    sys.exit(1)
print(f"✅ consistency OK — v{VERSION}: {n_skills} skills, {n_commands} commands, "
      f"{len(domain_dirs)} domain packs{' [strict]' if STRICT else ''}")
```

- [ ] **Step 2: 运行验证（宽松模式应通过，只出告警）**

```bash
python3 tools/check_consistency.py
```

Expected: 若干 `⚠️`（no skills yet / no domain packs yet / README missing）+ `✅ consistency OK — v1.0.0: 0 skills, 0 commands, 0 domain packs`

- [ ] **Step 3: 反向测试 --strict 应失败**

```bash
python3 tools/check_consistency.py --strict; echo "exit=$?"
```

Expected: `❌` + `exit=1`（基础设施未建齐时严格模式必须报错——证明守卫有牙齿）

- [ ] **Step 4: 提交**

```bash
git add tools/ && git commit -m "feat: consistency guard (version/counts/frontmatter/plugin-root/domain-schema/evals)"
```

### Task 6: CI 工作流

**Files:**
- Create: `.github/workflows/ci.yml`

**Interfaces:**
- Consumes: Task 5 守卫；M4 的 `mcp-server/tests/`（pytest 步骤对无测试目录容错，M4 后自动生效）
- Produces: push/PR 全量质量门

- [ ] **Step 1: 写 ci.yml（完整内容）**

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install check deps
        run: python -m pip install --quiet pyyaml pytest responses requests

      - name: Consistency guard
        run: python tools/check_consistency.py

      - name: Validate JSON manifests
        run: |
          python -c "import json; json.load(open('.claude-plugin/plugin.json'))"
          python -c "import json; json.load(open('.claude-plugin/marketplace.json'))"

      - name: Validate all YAML
        run: |
          python - <<'PY'
          import glob, sys, yaml
          bad = []
          for f in glob.glob("domains/**/*.y*ml", recursive=True) + glob.glob("skills/**/*.y*ml", recursive=True):
              try: yaml.safe_load(open(f, encoding="utf-8"))
              except Exception as e: bad.append(f"{f}: {e}")
          if bad: print("\n".join(bad)); sys.exit(1)
          print("YAML OK")
          PY

      - name: MCP server tests
        run: |
          if [ -d mcp-server/tests ]; then
            python -m pip install --quiet -r mcp-server/requirements.txt
            python -m pytest mcp-server/tests -v
          else
            echo "mcp-server/tests not present yet — skipping"
          fi

      - name: Syntax-check Python
        run: python -m compileall -q skills tools mcp-server || true
```

注意：`compileall ... || true` 仅 M1-M3 期间容错；Task 27 会移除 `|| true` 并给 guard 加 `--strict`。

- [ ] **Step 2: 提交**

```bash
git add .github && git commit -m "ci: guard + manifest/YAML validation + conditional mcp tests"
```

---

# Milestone 2 — 21 个 Skill（Tasks 7–15）

通用工序（每个 skill task 都执行，下文不再重复）：
① `mkdir -p skills/<name>` 并按 task 指示 copy MRP 源；② 应用该 task 的转换清单；③ 插入 `_conventions.md` §3 的 Domain Routing 标准块（在 When NOT to Use 之后）；④ 写 `commands/<name>.md`；⑤ `python3 tools/check_consistency.py` 通过；⑥ conventional commit。

**Command 文件模板**（每 task 用各自的〈字段〉实例化，结构逐字一致）：

```markdown
---
description: 〈一行英文能力描述（与 skill description 不同——这是给 slash 菜单看的）〉
argument-hint: 〈[输入提示]〉
---

# 〈Skill Title〉

〈一句话说明〉

Invoke the `〈skill-name〉` skill, which contains the authoritative workflow. Pass through the user's request: $ARGUMENTS

## Mandatory next step
After completion, suggest 〈衔接目标，与 SKILL.md 衔接规则一致〉.
```

**术语全局替换表**（所有 copy 来的文件先跑一遍，再做各 task 的专项改动）：

| 旧 | 新 |
|---|---|
| `Med-Research-Powers` / `MRP` | `Research-Powers` / `RP` |
| `med-research-powers` | `research-powers` |
| `/mrp:` | `/rp:` |
| `.mrp-state.json` / `.mrp-user-profile.json` | `.rp-state.json` / `.rp-user-profile.json` |
| `using-med-research-powers` | `using-research-powers` |
| `writing-mrp-skills` | `writing-rp-skills` |
| `pubmed-search`（skill 名引用） | `academic-search` |
| `journal-selection` | `venue-selection` |
| `期刊`（泛指投稿目标处） | `期刊/会议（venue）` |
| `mcp__claude_ai_PubMed__*`（工具引用） | research-search MCP 工具（见 Task 11 工具名表） |

### Task 7: using-research-powers（编排器，重写）

**Files:**
- Create: `skills/using-research-powers/SKILL.md`
- Create: `skills/using-research-powers/references/state-schemas.md`（copy 自 `$MRP/skills/using-med-research-powers/references/state-schemas.md` 后改名词）
- Create: `commands/using-rp.md`

**Interfaces:**
- Consumes: hook 的路由表（Task 3）、`_conventions.md`
- Produces: 全局路由表 + Checkpoint 报告格式 + Fast-track + Hard Checkpoint 定义——其余 20 个 skill 的衔接规则引用这里的机制名

- [ ] **Step 1: copy 源文件并全局替换术语**

```bash
mkdir -p skills/using-research-powers/references
cp "$MRP/skills/using-med-research-powers/SKILL.md" skills/using-research-powers/SKILL.md
cp "$MRP/skills/using-med-research-powers/references/state-schemas.md" skills/using-research-powers/references/
# 应用全局替换表；state-schemas.md 中 .mrp-* → .rp-*，profile schema 增加 "domains": ["medical"|"ai-cs"|"natural-science", ...] 必填数组字段
```

- [ ] **Step 2: 重写 frontmatter（逐字）**

```yaml
---
name: using-research-powers
description: Use when any research-related task is detected. This is the orchestrator — check it before any scientific response. Triggers on any mention of 论文、数据分析、统计、图表、文献、研究设计、伦理、投稿、benchmark、实验.
---
```

- [ ] **Step 3: 专项改动清单**

1. Workflow 的路由表：替换为 Task 3 hook 中的 18 行路由表（保持两处一致——守卫不查表内容，人工保证，M5 Task 27 复核）
2. 新增一节 `## Domain Routing Protocol`（插在 Core Rule 之后），内容 = `_conventions.md` §3 标准块 + 下面这段多领域示例（逐字）：

```markdown
**多领域示例**：`"domains": ["medical", "ai-cs"]`（医学 AI 研究者）
→ reporting-standards 同时检查 TRIPOD-LLM（medical 包）与 NeurIPS checklist（ai-cs 包）
→ venue-selection 同时给出期刊（npj Digital Medicine）与会议（MICCAI/NeurIPS）候选
→ research-ethics 取两包 ethics.yaml 的并集（人类受试者 + 模型双用途）
```

3. Checkpoint 报告格式、Fast-track、Hard Checkpoints 三节原样保留（已验证机制）
4. `新项目冷启动` 一节中 5 个 profile 问题替换为 Task 3 hook 中的 5 问（domains 第一问）

- [ ] **Step 4: 写 commands/using-rp.md（模板实例化：description="Orchestrator for all RP skills — routing rules, domain packs, pipeline, and checkpoints"；argument-hint="[research task]"；next step="the routed skill"）**

- [ ] **Step 5: 守卫 + 提交**

```bash
python3 tools/check_consistency.py   # 1 skill / 1 command，应 OK
git add skills/using-research-powers commands/using-rp.md
git commit -m "feat(skill): using-research-powers orchestrator with domain routing protocol"
```

### Task 8: 极轻改 ×2 — revision-response、team-collaboration

**Files:**
- Create: `skills/revision-response/`（SKILL.md + references/revision-strategy.yaml + references/revision-templates.md，copy 自 `$MRP/skills/revision-response/`）
- Create: `skills/team-collaboration/`（SKILL.md + references/parallel-scenarios.md，copy 自 `$MRP/skills/team-collaboration/`）
- Create: `commands/revision-response.md`, `commands/team-collaboration.md`

**Interfaces:**
- Consumes: 全局替换表；Domain Routing 标准块
- Produces: 无对外接口（终端 skill）

- [ ] **Step 1: copy 两个 skill 全目录 + 全局术语替换**（这两个 skill 经审计 0 医学耦合）
- [ ] **Step 2: 各插入 Domain Routing 块**——revision-response 的「本 skill 需要的领域内容」填 `无（领域无关）——仅在审稿意见涉及规范时转 reporting-standards`；team-collaboration 填 `无（领域无关）`
- [ ] **Step 3: frontmatter description 检查**：源 description 若含 "医学"/"journal" 措辞改为领域中立；确保 ≤200 字符、以 Use when 开头
- [ ] **Step 4: 写两个 command**（模板实例化：revision-response → description="Plan revision strategy + draft point-by-point reviewer responses (rebuttal letter)"，argument-hint="[reviewer comments]"，next="pre-submission-verification before resubmitting"；team-collaboration → description="Run multi-agent parallel research tasks (lead + specialist agents)"，argument-hint="[parallel task]"，next="merge results and continue the pipeline"）
- [ ] **Step 5: 守卫（3 skills/3 commands）+ 提交** `feat(skill): revision-response + team-collaboration (domain-neutral port)`

### Task 9: 轻改 ×6 + 领域无关脚本随迁

**Files:**
- Create: `skills/data-analysis-planning/`（SKILL.md + references/stat-method-decision-tree.yaml；**omics-methods.md 不迁**——归 Task 16 medical 包）
- Create: `skills/statistical-analysis/`（SKILL.md + references/output-templates.md + scripts/{analysis_template,assumption_tests,power_analysis}.py）
- Create: `skills/figure-generation/`（SKILL.md + references/figure-specs.yaml + scripts/pub_style.py）
- Create: `skills/manuscript-export/`（SKILL.md + scripts/export_docx.py）
- Create: `skills/peer-review-simulation/`（SKILL.md + references/{report-template.md,scoring-rubric.yaml}）
- Create: `skills/pre-submission-verification/`（SKILL.md + references/{gates-checklist.yaml,readiness-report-template.md}）
- Create: 对应 6 个 `commands/*.md`

**Interfaces:**
- Consumes: MRP 同名目录（脚本文件 **原样 copy，不改代码**——它们本就领域无关）
- Produces: `export_docx.py` CLI（Task 13 manuscript-writing 引用）；6-gate 机制（多个 skill 衔接引用）

- [ ] **Step 1: copy 六个 skill 目录 + 全局替换**
- [ ] **Step 2: 各 skill 专项改动（逐条执行）**
  1. **data-analysis-planning**：删去 SKILL.md 中对 `references/omics-methods.md` 的引用行，改为「组学等领域特有方法 → 读激活领域包的 `study-templates/`（如 `${CLAUDE_PLUGIN_ROOT}/domains/medical/study-templates/omics-methods.md`）」；决策树 yaml 保留（统计通用）
  2. **statistical-analysis**：脚本路径改为 `${CLAUDE_PLUGIN_ROOT}/skills/statistical-analysis/scripts/...`（MRP v6.2.3 已是此格式，替换 skill 路径前缀即可）
  3. **figure-generation**：「期刊配色」一节改为从领域包读：`${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml` 的 notes 字段 + pub_style.py 的 COLORS 表作为默认
  4. **manuscript-export**：`--yaml` 参数说明改为指向领域包 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml`；章节顺序表增加一行 `IEEE/ACM conference → title-page, abstract, introduction, related-work, methods, results, discussion, references`（export_docx.py 的 ieee family 已存在，无需改代码）
  5. **peer-review-simulation**：Workflow 增补一条「若激活 ai-cs 域：4 位 reviewer 外追加第 5 位『复现性 reviewer』（检查代码/数据/超参数可获得性，对照 ai-cs 包 NeurIPS checklist 25-28 条）」
  6. **pre-submission-verification**：Gate 1（规范）描述改为「按 Domain Routing 从激活领域包的 standards-index.yaml 匹配」；Gate 5（伦理）同理指向领域包 ethics.yaml；6-gate 骨架不动
- [ ] **Step 3: 各插入 Domain Routing 块**（需要的领域内容分别为：study-templates / 无 / venue-templates.yaml / venue-templates.yaml / reporting-standards + ethics / reporting-standards + ethics）
- [ ] **Step 4: 写 6 个 command**（模板实例化，description 分别为："Plan statistical analysis before execution (SAP)" / "Execute statistical analysis per the approved plan" / "Create publication-quality figures (venue styles, ≥300 DPI, colorblind-safe)" / "Convert manuscript Markdown to venue-formatted .docx" / "Simulate peer review to find problems before submission" / "MANDATORY 6-gate pre-submission verification"）
- [ ] **Step 5: 守卫（9/9）+ 提交** `feat(skill): 6 light-touch skills ported with domain-pack wiring`

### Task 10: 中改 ×6

**Files:**
- Create: `skills/research-question-formulation/`, `skills/literature-synthesis/`, `skills/data-collection-tools/`（+references/tool-catalog.yaml）, `skills/reporting-standards/`, `skills/submission-preparation/`（+references/{cover-letter-template.md,submission-systems.yaml}）, `skills/writing-rp-skills/`
- Create: 对应 6 个 `commands/*.md`

**Interfaces:**
- Consumes: 领域包 manifest 的 `literature_sources` / `venue_types`（Task 16-18 产出，此处按 schema 引用）
- Produces: writing-rp-skills 定义的 skill 编写规则（引用 `_conventions.md`）

- [ ] **Step 1: copy + 全局替换**（源目录见映射表；writing-rp-skills 源为 writing-mrp-skills）
- [ ] **Step 2: 各 skill 专项改动**
  1. **research-question-formulation**：Workflow 的问题框架改为两轨——通用轨「**变量-关系-语境**框架（自变量/因变量/调节变量 + 预期关系 + 适用范围）+ FINER 评分」；医学轨「domains 含 medical 时用 PICO（原内容保留为分支）」；ai-cs 轨补一句「benchmark 类问题：明确『在什么任务分布上、比什么基线、用什么指标』三要素」
  2. **literature-synthesis**：数据库选择表（源 SKILL.md 31-35 行）替换为「从激活领域包 manifest.yaml 的 `literature_sources` 读取主库序 + 补充库」；PRISMA 流程/去重/gap map 全保留；WebSearch 兜底段保留
  3. **data-collection-tools**：工具类型表增加两行「网络数据采集脚本（爬虫/API 拉取，注明 robots 与 ToS 检查）」「仪器/日志数据模板（时间戳规范、单位、缺失值约定）」；CRF/标注表/问卷原内容保留
  4. **reporting-standards**：匹配逻辑改为「研究类型 → 查激活领域包 `reporting-standards/standards-index.yaml`（多领域并集，全部适用规范都列出）」；删除 SKILL.md 内嵌的医学规范速查表（内容随 Task 16 进 medical 包）
  5. **submission-preparation**：系统指南增加 OpenReview（rebuttal 期规则/匿名政策）与 CMT 两节，与 ScholarOne/EM 并列；cover-letter 模板保留（通用）
  6. **writing-rp-skills**：规范正文改为引用 `${CLAUDE_PLUGIN_ROOT}/skills/_conventions.md` 为权威（避免两处维护）；新增一节「贡献领域包」指向 `${CLAUDE_PLUGIN_ROOT}/domains/_schema.md`；测试方法/贡献流程保留
- [ ] **Step 3: 插入 Domain Routing 块**（需要的领域内容：无 / manifest.literature_sources / study-templates / reporting-standards / venue-templates.notes / 无）
- [ ] **Step 4: 写 6 个 command**（description："Turn a vague idea into a clear testable question + hypothesis" / "Systematically search and synthesize research literature (PRISMA flow + gap map)" / "Generate data collection instruments, scripts, and templates from a study protocol" / "Match study type to its reporting guidelines across active domains" / "Write the cover letter and get submission-system guidance (journals + OpenReview/CMT)" / "Create, test, or improve a research-powers skill or domain pack"）
- [ ] **Step 5: 守卫（15/15）+ 提交** `feat(skill): 6 medium-touch skills generalized (two-track question framework, domain-routed standards)`

### Task 11: academic-search（重写自 pubmed-search）

**Files:**
- Create: `skills/academic-search/SKILL.md`
- Create: `skills/academic-search/references/output-templates.md`（copy 自 `$MRP/skills/pubmed-search/references/output-templates.md`，去 PubMed 专属措辞）
- Create: `commands/academic-search.md`

**Interfaces:**
- Consumes: research-search MCP 工具（Task 24 实现；工具名以本 task 表格为准，M4 必须与此一致）：
  `search_papers(query, sources?, limit?, year_from?, year_to?)` / `get_metadata(ids)` / `verify_citation(citation_text)` / `find_related(paper_id, limit?)` / `export_citations(ids, format, output_path?)`
- Produces: 引用验证工作流（citation-export、literature-synthesis、pre-submission Gate 3 引用）

- [ ] **Step 1: 以 `$MRP/skills/pubmed-search/SKILL.md` 为底稿 copy + 全局替换**
- [ ] **Step 2: 重写 frontmatter（逐字）**

```yaml
---
name: academic-search
description: Use when searching literature, verifying citations, or fetching paper metadata across PubMed/arXiv/CrossRef/Semantic Scholar. Triggers on "检索文献"、"查论文"、"这篇文献存在吗"、"DOI"、"PMID"、"arXiv"、"引用验证"、"找相关文献".
---
```

- [ ] **Step 3: 重写 Workflow 为四源版（结构保留原三段式：检索→验证→取详情，内容按下表改写）**

| 原（PubMed MCP） | 新（research-search MCP） |
|---|---|
| `mcp__claude_ai_PubMed__search_articles` | `search_papers`——sources 缺省时按激活领域包 manifest.literature_sources 顺序 |
| `get_article_metadata` | `get_metadata`（PMID/DOI/arXiv ID 混合数组） |
| 引用真实性验证（防幻觉）三步法 | 保留三步法，底层换 `verify_citation`；阈值：标题相似度 ≥0.85 判 verified，0.6–0.85 判 suspicious 需人工，<0.6 判 not-found |
| MeSH 策略节 | 保留但标注「仅 pubmed 源支持 MeSH；arXiv 用 cat: 分类；CrossRef 用 query.bibliographic」 |
| 相关文献 | `find_related`（S2 引用网络） |

新增一节 `## 环境兜底`（逐字）：

```markdown
## 环境兜底

- 若会话中存在 claude.ai PubMed MCP（`mcp__claude_ai_PubMed__*`），医学检索优先用它（结果含 MeSH，更全），
  其余源仍走 research-search。
- research-search MCP 不可用（未装 python3/依赖）→ 降级 WebSearch：
  `site:arxiv.org <query>` / `site:pubmed.ncbi.nlm.nih.gov <query>`，并提示用户安装依赖恢复完整能力。
- **PubMed 工具的引用输出必须带 PubMed 溯源与 DOI 链接**（沿用 MRP 规则）。
```

- [ ] **Step 4: Domain Routing 块**（需要的领域内容：manifest.literature_sources）；写 command（description="Search literature, verify citations, or fetch metadata via the 4-source research-search MCP"，argument-hint="[query or citation]"，next="literature-synthesis for systematic review, or citation-export for reference files"）
- [ ] **Step 5: 守卫（16/16）+ 提交** `feat(skill): academic-search — 4-source literature workflow with citation verification`

### Task 12: study-design（重写）

**Files:**
- Create: `skills/study-design/SKILL.md`
- Create: `skills/study-design/references/design-typology.yaml`（新写，下方给全量骨架）
- Create: `skills/study-design/references/metrics-and-reporting.yaml`（copy 自 `$MRP` 同名文件，医学专属条目移除——它们随 Task 16 进 medical 包 study-templates/）
- Create: `commands/study-design.md`

**Interfaces:**
- Consumes: 领域包 `study-templates/`（medical 的动物/qPCR/WB 模板、ai-cs 的 benchmark/ablation 模板）
- Produces: `study-protocol.md` 产物（Hard Checkpoint #1）；类型学供 data-collection-tools/data-analysis-planning 引用

- [ ] **Step 1: 以 `$MRP/skills/study-design/SKILL.md`（698 行）为底稿。保留骨架：统一入口 → 类型路由 → 逐类设计要点 → 样本量/功效 → 协议模板 → Hard Checkpoint。**
- [ ] **Step 2: 类型路由从「临床/基础/AI-ML/定性/问卷」5 类改为 6 类通用类型学，写入 references/design-typology.yaml（完整骨架逐字）：**

```yaml
# 通用研究设计类型学 — study-design 路由的数据源
types:
  - id: experimental
    name: 实验研究（干预/对照）
    examples: [RCT(medical), 材料对照实验, A/B test]
    key_decisions: [随机化单位, 对照设置, 盲法可行性, 主要终点]
    domain_templates: { medical: study-templates/, natural-science: study-templates/ }
  - id: observational
    name: 观察研究
    examples: [队列, 病例对照(medical), 横断面调查, 野外观测]
    key_decisions: [暴露/结局定义, 混杂控制, 时间性]
  - id: computational-benchmark
    name: 计算基准 / 模型评测
    examples: [模型横评, 数据集基准, ablation]
    key_decisions: [任务分布与数据划分, 基线选择, 指标族, 统计检验(多次运行/种子), 泄漏防护]
    domain_templates: { ai-cs: study-templates/ }
  - id: simulation
    name: 仿真研究
    examples: [数值模拟, Monte Carlo, 数字孪生]
    key_decisions: [模型假设与验证(V&V), 参数扫描范围, 敏感性分析, 与实测对齐]
  - id: qualitative
    name: 定性研究
    examples: [访谈, 焦点组, 案例研究]
    key_decisions: [抽样策略, 饱和判定, 编码框架, 反思性]
  - id: survey
    name: 问卷/量表
    examples: [横断面问卷, Delphi, 用户研究]
    key_decisions: [抽样框, 量表信效度, 样本量, 无应答处理]
```

- [ ] **Step 3: 专项改动清单**
  1. 每类设计要点一节：医学专属内容（临床分期路由、IDEAL、动物模型细节）删除，替换为一行指针「medical 域细化 → `${CLAUDE_PLUGIN_ROOT}/domains/medical/study-templates/`」；新写 computational-benchmark 与 simulation 两节的设计要点（≥15 行each：数据划分带 4-band 表——从 `$MRP` 同 skill 的 AI 数据划分表原样搬入 benchmark 节；基线/指标/多种子统计；V&V/敏感性）
  2. 样本量一节保留，脚本路径改 `${CLAUDE_PLUGIN_ROOT}/skills/statistical-analysis/scripts/power_analysis.py`；补「benchmark 的 n = 运行次数×种子数，报告均值±95%CI」
  3. Hard Checkpoint 声明保留：protocol 未经用户确认不得进入下一 skill
- [ ] **Step 4: frontmatter（逐字）**

```yaml
---
name: study-design
description: Use when designing any research study protocol (experimental/observational/benchmark/simulation/qualitative/survey). Triggers on "研究设计"、"样本量"、"protocol"、"benchmark设计"、"实验方案"、"study design"、"ablation".
---
```

- [ ] **Step 5: Domain Routing 块（需要：study-templates/ + reporting-standards 预告）；command（description="Design a research protocol for any study type across domains"，argument-hint="[study idea]"，next="data-collection-tools and venue-selection (early)"）；守卫（17/17）+ 提交** `feat(skill): study-design — 6-type universal typology with domain templates`

### Task 13: manuscript-writing + venue-selection（重写 ×2）

**Files:**
- Create: `skills/manuscript-writing/SKILL.md`（底稿 `$MRP/skills/manuscript-writing/SKILL.md`；**journal-templates.yaml 不迁入本 skill**——归 Task 16 medical 包）
- Create: `skills/venue-selection/SKILL.md`（底稿 `$MRP/skills/journal-selection/SKILL.md`）
- Create: `commands/manuscript-writing.md`, `commands/venue-selection.md`

**Interfaces:**
- Consumes: 领域包 `venue-templates.yaml`（格式要求）+ manifest.venue_types
- Produces: `manuscript/` 产物结构（manuscript-export 消费）；`venue-selection-report.md`（Hard Checkpoint #3）

- [ ] **Step 1（manuscript-writing）: copy + 全局替换后专项改动**
  1. 期刊模板引用全部改为 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/venue-templates.yaml`；未命中 venue 时保留原「WebSearch 补全模板」流程
  2. 文章类型路由保留 IMRaD + 5 种综述；新增「会议论文」分支（逐字要点）：`页数限制按 venue 条目 word_limit 的 pages 语义；related-work 独立成节；contributions 列表放 Introduction 末尾；附录/补充材料政策查 venue notes；LaTeX venue（IEEE/ACM/NeurIPS 类）→ 产出 .md 后提示用户套官方模板，不做 .docx`
  3. Methods 可复现性小节增加 ai-cs 分支：「代码/数据可得性声明、超参数表、计算资源（GPU 型号×卡时）」
- [ ] **Step 2（venue-selection）: copy + 全局替换后专项改动**
  1. 改名影响全文：journal → venue；评分维度表在 MRP 的 9 维（scope 匹配/IF/审稿周期/OA 费用/字数上限/接收率/读者群/规范要求/投稿体验，总分 45）基础上，当 venue_types 含 conference 时替换 2 维：`IF → CORE/CCF 等级`、`审稿周期 → 截稿日期距今 + rebuttal 政策`，总分仍 45、三档阈值不变（≥36/≥29/≥22）
  2. 3-tier cascade 策略保留（冲刺/匹配/保底）；产物文件名 `venue-selection-report.md`
  3. Hard Checkpoint #3 声明保留
- [ ] **Step 3: 两个 frontmatter（逐字）**

```yaml
---
name: manuscript-writing
description: Use when drafting a research manuscript or review (journal article or conference paper). Triggers on "写论文"、"写稿子"、"写Methods"、"写综述"、"manuscript"、"paper"、"投稿"、"systematic review".
---
```

```yaml
---
name: venue-selection
description: Use when choosing a target journal or conference. Triggers on "投哪个期刊"、"投哪个会"、"选刊"、"venue"、"impact factor"、"CCF"、"deadline"、"投稿目标".
---
```

- [ ] **Step 4: Domain Routing 块（两者均需 venue-templates.yaml + manifest.venue_types）；两个 command（description="Draft a research manuscript per IMRaD or conference format" / "Choose the best target venue — journals and conferences, scored matching + 3-tier cascade"）；守卫（19/19）+ 提交** `feat(skill): manuscript-writing (conference branch) + venue-selection (journal/conference dual-track)`

### Task 14: research-ethics（重写）

**Files:**
- Create: `skills/research-ethics/SKILL.md`（底稿 `$MRP/skills/research-ethics/SKILL.md`；ethics-checklist.yaml 医学部分随 Task 16 进 medical 包，本 skill 不带 references）
- Create: `commands/research-ethics.md`

**Interfaces:**
- Consumes: 领域包 `ethics.yaml`（5 顶层键，见 `_schema.md`）+ manifest.ethics_level
- Produces: ethics 审查结论（pre-submission Gate 5 消费）

- [ ] **Step 1: copy + 全局替换。Workflow 重构为五类通用框架（章节标题逐字）：**

```markdown
### 1. 人类受试者（Human Subjects）
IRB/伦理委员会必要性判定（含豁免情形：公开数据集、匿名问卷）；知情同意；弱势群体。
### 2. 动物研究（Animal Research）
IACUC/实验动物伦理；3R 原则；ARRIVE 报告衔接。
### 3. 数据隐私与许可（Data Privacy & Licensing）
个人数据（GDPR/PIPL 场景意识）；数据集许可证与再分发权；抓取数据的 ToS/robots 合规。
### 4. AI 伦理与双用途（AI Ethics & Dual-Use）
模型误用风险陈述；生成内容标识；受限领域（生物序列设计等）双用途审查；作者署名中 AI 使用披露。
### 5. 生物安全与野外作业（Biosafety & Field Work）
生物安全等级；采样/野外许可；文化与社区知情。
```

每类末尾一行：「领域细则 → 激活领域包 `ethics.yaml` 对应键；ethics_level=strict 的领域（如 medical）任何人类数据都需 IRB 结论文字」

- [ ] **Step 2: MRP 的「伦理是提醒不强制」原则保留**（用户既有偏好）：输出为清单+建议声明文字，不阻塞流程；仅 pre-submission Gate 5 要求「已回应每条提醒」
- [ ] **Step 3: frontmatter（逐字）**

```yaml
---
name: research-ethics
description: Use when checking ethical compliance — human subjects, animals, data licensing, AI dual-use, biosafety. Triggers on "伦理"、"IRB"、"知情同意"、"数据许可"、"隐私"、"dual-use"、"IACUC".
---
```

- [ ] **Step 4: Domain Routing 块（需要：ethics.yaml + manifest.ethics_level）；command（description="Check ethical compliance across 5 categories and draft statements"，argument-hint="[study/data description]"，next="carry conclusions into pre-submission-verification Gate 5"）；守卫（20/20）+ 提交** `feat(skill): research-ethics — 5-category universal framework, domain-pack refined`

### Task 15: citation-export（新增 skill）

**Files:**
- Create: `skills/citation-export/SKILL.md`（全新，正文完整写出）
- Create: `commands/citation-export.md`

**Interfaces:**
- Consumes: research-search MCP `export_citations(ids, format, output_path?)` 与 `get_metadata(ids)`（Task 24）；离线兜底 CLI `python3 ${CLAUDE_PLUGIN_ROOT}/mcp-server/converters.py`（Task 19）
- Produces: `references.{ris|bib|enw}` 文件供 EndNote/Zotero/BibTeX 导入

- [ ] **Step 1: 写 SKILL.md（完整正文，约 90 行）**——frontmatter 逐字：

```yaml
---
name: citation-export
description: Use when exporting verified references to reference-manager files. Triggers on "导出参考文献"、"EndNote"、"Zotero"、"BibTeX"、"RIS"、"引文格式"、"reference file".
---
```

正文必备内容（按 `_conventions.md` 章节结构写全）：
1. **Overview**：一句话——已验证的引用一键导出为 .ris/.bib/.enw，绝不导出未经 verify_citation 确认的条目（防幻觉引用进 EndNote）
2. **When to Use / When NOT to Use**（NOT：文内引用格式化——那是 manuscript-writing 的事；文献检索本身——那是 academic-search）
3. **Domain Routing 块**（需要的领域内容：无——格式领域无关）
4. **Workflow** 三步（逐字写入 SKILL.md）：

```markdown
### Step 1: 收集并验证 ID
输入可为 DOI/PMID/arXiv ID 列表、academic-search 的检索结果、或 manuscript/references.md。
自由文本引用先经 academic-search 的 verify_citation 得到 ID；**验证失败的条目单独列出，绝不写入导出文件**。

### Step 2: 导出
调 research-search MCP：`export_citations(ids=[...], format="ris"|"bibtex"|"enw", output_path="references.ris")`
MCP 不可用时降级 CLI：
`python3 ${CLAUDE_PLUGIN_ROOT}/mcp-server/converters.py --format ris --in refs.json --out references.ris`
（refs.json 为 get_metadata 输出的记录数组）

### Step 3: 导入指引 + 校验报告
输出：文件路径、条目数、缺字段警告表（无 DOI/无年份的条目）、目标软件导入步骤
（EndNote: File→Import→RIS；Zotero: File→Import；LaTeX: \bibliography 引用 .bib）。
```

5. **Common Mistakes**（≥3，逐字）：「幻觉引用直接导出 → 必须先 verify」/「.bib 的 key 冲突 → converters 自动 slug 去重（作者+年+首词）」/「中文期刊名进 .ris → 保留原名，不翻译」
6. **Convergence**：文件生成 + 校验报告 0 error + 用户确认导入成功
7. **衔接规则**：强制——导出前置 academic-search 验证；可选——pre-submission Gate 3 用本 skill 的校验报告

- [ ] **Step 2: command（description="Export verified references to .ris/.bib/.enw for EndNote/Zotero/BibTeX"，argument-hint="[DOIs/PMIDs or references.md path]"，next="attach the file to your submission package"）**
- [ ] **Step 3: 守卫（21/21 skills=commands ✔）+ 提交** `feat(skill): citation-export — verified-only reference file export`

---

# Milestone 3 — 领域包（Tasks 16–18）

### Task 16: domains/medical（从 MRP 移植）

**Files:**
- Create: `domains/medical/manifest.yaml`
- Create: `domains/medical/reporting-standards/`（copy `$MRP/skills/reporting-standards/references/checklists/{standards-index.yaml,consort-2025.yaml}`）
- Create: `domains/medical/venue-templates.yaml`（copy `$MRP/skills/manuscript-writing/references/journal-templates.yaml`）
- Create: `domains/medical/ethics.yaml`（改写自 `$MRP/skills/research-ethics/references/ethics-checklist.yaml`）
- Create: `domains/medical/study-templates/`（copy `$MRP/skills/study-design/references/experiment-templates/{animal-study,qpcr,western-blot}.md` + `$MRP/skills/study-design/references/{protocol-templates.md,survey-qualitative.yaml}` + `$MRP/skills/data-analysis-planning/references/omics-methods.md`）

**Interfaces:**
- Consumes: `_schema.md`；MRP v6.2.3 文件（只读 copy）
- Produces: 完整 medical 包（41 规范 + 234 venue）——RP 的医学能力与 MRP 对齐（spec §7 风险 1 的对策）

- [ ] **Step 1: 写 manifest.yaml（逐字）**

```yaml
id: medical
name: 医学研究 / Medical Research
literature_sources: [pubmed, crossref, semanticscholar]
venue_types: [journal]
ethics_level: strict
default_standards_index: reporting-standards/standards-index.yaml
```

- [ ] **Step 2: copy 各文件（命令逐字）**

```bash
M="$MRP/skills"
mkdir -p domains/medical/reporting-standards domains/medical/study-templates
cp "$M/reporting-standards/references/checklists/standards-index.yaml" domains/medical/reporting-standards/
cp "$M/reporting-standards/references/checklists/consort-2025.yaml"    domains/medical/reporting-standards/
cp "$M/manuscript-writing/references/journal-templates.yaml"          domains/medical/venue-templates.yaml
cp "$M/study-design/references/experiment-templates/"*.md             domains/medical/study-templates/
cp "$M/study-design/references/protocol-templates.md"                 domains/medical/study-templates/
cp "$M/study-design/references/survey-qualitative.yaml"               domains/medical/study-templates/
cp "$M/data-analysis-planning/references/omics-methods.md"            domains/medical/study-templates/
```

- [ ] **Step 3: venue-templates.yaml 适配 schema**：每条已有 `id/journal/...`——把键 `journal:` 批量改为 `venue:`，并给每条加 `type: journal`（脚本或批量编辑）；文件顶部 `templates:`/`defaults:` 结构已符合 schema 无需动
- [ ] **Step 4: 写 ethics.yaml**：把 MRP ethics-checklist.yaml 条目按 5 顶层键重组（human_subjects: IRB/知情同意/HIPAA 类条目；animal: IACUC/ARRIVE；data_privacy_licensing: 去标识化/DUA；ai_dual_use: TRIPOD-LLM 披露条目；biosafety_field: 生物样本条目）；每条目 `{item, requirement, applies_when}` 三键
- [ ] **Step 5: 验证 + 提交**

```bash
python3 tools/check_consistency.py    # domain schema 4 必需文件 ✔
python3 - <<'PY'
import yaml
vt = yaml.safe_load(open('domains/medical/venue-templates.yaml'))
si = yaml.safe_load(open('domains/medical/reporting-standards/standards-index.yaml'))
assert len(vt['templates']) == 234, len(vt['templates'])
assert len(si['standards']) == 41, len(si['standards'])
print("medical pack: 234 venues, 41 standards ✔")
PY
git add domains/medical && git commit -m "feat(domain): medical pack ported from MRP v6.2.3 (41 standards, 234 venues)"
```

### Task 17: domains/ai-cs（新建）

**Files:**
- Create: `domains/ai-cs/manifest.yaml`, `venue-templates.yaml`, `reporting-standards/standards-index.yaml`, `ethics.yaml`, `study-templates/{benchmark-design.md,ablation-study.md,user-study.md}`

**Interfaces:**
- Consumes: `_schema.md`
- Produces: ai-cs 包（≥25 venue、≥6 标准）——spec §7 风险 4 的验收线

- [ ] **Step 1: manifest.yaml（逐字）**

```yaml
id: ai-cs
name: AI / 计算机科学 / 工程
literature_sources: [arxiv, semanticscholar, crossref]
venue_types: [conference, journal]
ethics_level: standard
default_standards_index: reporting-standards/standards-index.yaml
```

- [ ] **Step 2: venue-templates.yaml**——覆盖清单（每条按 schema 填全字段，**逐条 WebSearch 核实 word_limit/页数与政策，禁止凭记忆填**）：
  会议：NeurIPS, ICML, ICLR, CVPR, ICCV, ECCV, ACL, EMNLP, NAACL, AAAI, IJCAI, KDD, WWW, SIGIR, CHI, MICCAI, AISTATS, COLM；期刊：TPAMI, JMLR, TMLR, IJCV, TACL, IEEE-TMI, IEEE-JBHI, Nature Machine Intelligence, npj Digital Medicine(交叉,标 field: med-ai)。共 ≥25 条。3 条完整示例（逐字，其余同构）：

```yaml
templates:
  - id: neurips
    venue: "NeurIPS (Conference on Neural Information Processing Systems)"
    type: conference
    field: machine-learning
    word_limit: "9 pages main text (camera-ready +1), unlimited appendix"
    abstract: "unstructured, no hard word cap"
    references: "no limit (not counted in page limit)"
    sections: [introduction, related-work, methods, experiments, discussion, references]
    notes: "Paper checklist mandatory; OpenReview double-blind; rebuttal phase; NeurIPS LaTeX style required"
  - id: tpami
    venue: "IEEE Transactions on Pattern Analysis and Machine Intelligence"
    type: journal
    field: computer-vision
    word_limit: "regular paper ~14 pages double-column incl. figures"
    abstract: "unstructured, 100-200 words"
    references: "no limit"
    sections: [introduction, related-work, methods, experiments, conclusion, references]
    notes: "IEEE two-column template; over-length page charges; single-blind"
  - id: jmlr
    venue: "Journal of Machine Learning Research"
    type: journal
    field: machine-learning
    word_limit: "no limit"
    abstract: "unstructured"
    references: "no limit"
    sections: [introduction, related-work, methods, experiments, conclusion, references]
    notes: "open access no APC; JMLR LaTeX style; code submission encouraged"
defaults:
  fallback_family: ieee
```

- [ ] **Step 3: reporting-standards/standards-index.yaml**（条目逐字，≥6 条）：

```yaml
standards:
  - id: neurips-checklist
    name: NeurIPS Paper Checklist
    items: 15
    for: "ML conference papers — claims/limitations/theory/reproducibility/ethics"
  - id: model-cards
    name: Model Cards (Mitchell et al. 2019)
    items: 9
    for: "Released or evaluated models — intended use, metrics, bias"
  - id: datasheets-datasets
    name: Datasheets for Datasets (Gebru et al. 2021)
    items: 7
    for: "New or modified datasets — motivation, composition, collection, uses"
  - id: reforms
    name: REFORMS (Kapoor et al. 2024)
    items: 32
    for: "ML-based science — reporting standards across 8 modules"
  - id: mlflow-repro
    name: ML Reproducibility Checklist (Pineau et al.)
    items: 21
    for: "Any empirical ML result — code/data/spec of models and runs"
  - id: acm-artifacts
    name: ACM Artifact Review & Badging v1.1
    items: 3
    for: "Systems/SE papers — artifacts available/evaluated/reproduced badges"
```

- [ ] **Step 4: ethics.yaml**（5 键各 ≥2 条，示例逐字——其余同构补全）：

```yaml
human_subjects:
  - item: "Human evaluation / user study IRB"
    requirement: "Crowdworker or lab user studies need IRB or exemption note; report pay rate vs local minimum wage"
    applies_when: "any human annotation, evaluation, or interaction"
data_privacy_licensing:
  - item: "Dataset license compatibility"
    requirement: "Verify each dataset's license permits research use and redistribution of derivatives; cite license in paper"
    applies_when: "any external dataset"
  - item: "Scraped data compliance"
    requirement: "Respect robots.txt/ToS; document collection date and filtering; PII removal pass"
    applies_when: "web-collected data"
ai_dual_use:
  - item: "Misuse potential statement"
    requirement: "Broader-impact section covering plausible misuse and mitigations"
    applies_when: "generative models, surveillance-capable systems, security research"
animal: []
biosafety_field: []
```

- [ ] **Step 5: study-templates 三个 md**——benchmark-design.md（章节：任务定义/数据划分与泄漏防护/基线选择原则/指标族与聚合/多种子统计/算力预算表）、ablation-study.md（因子选择/一次一因子 vs 组合/报告表格式）、user-study.md（任务设计/参与者招募与报酬/量表/统计）。每个 ≥40 行实质内容，写作时对照 NeurIPS checklist 措辞
- [ ] **Step 6: 验证 + 提交**

```bash
python3 tools/check_consistency.py
python3 -c "import yaml; vt=yaml.safe_load(open('domains/ai-cs/venue-templates.yaml')); assert len(vt['templates'])>=25; print(len(vt['templates']),'venues ✔')"
git add domains/ai-cs && git commit -m "feat(domain): ai-cs pack (25+ venues, 6 reporting standards, benchmark templates)"
```

### Task 18: domains/natural-science（新建）

**Files:**
- Create: `domains/natural-science/manifest.yaml`, `venue-templates.yaml`, `reporting-standards/standards-index.yaml`, `ethics.yaml`, `study-templates/{lab-experiment-protocol.md,field-study.md}`

**Interfaces:**
- Consumes: `_schema.md`
- Produces: natural-science 包（≥15 venue、≥5 标准）

- [ ] **Step 1: manifest.yaml（逐字）**

```yaml
id: natural-science
name: 自然科学 / Natural Sciences
literature_sources: [crossref, semanticscholar, arxiv]
venue_types: [journal]
ethics_level: standard
default_standards_index: reporting-standards/standards-index.yaml
```

- [ ] **Step 2: venue-templates.yaml**（≥15 条，逐条 WebSearch 核实）：Nature, Science, PNAS, Nature Communications, Science Advances, Nature Physics, Nature Chemistry, Nature Materials, Physical Review Letters, Physical Review X, JACS, Angewandte Chemie, Cell, eLife, PLOS Biology, Current Biology。`defaults.fallback_family: nature`
- [ ] **Step 3: standards-index.yaml**（≥5 条）：ARRIVE 2.0（动物，从 medical 包同条目复制——两包各自独立维护）、MIAME（微阵列）、MINSEQE（测序）、FAIR data principles（4 项）、Nature Reporting Summary（生命科学统计与材料）
- [ ] **Step 4: ethics.yaml**：animal（IACUC/ARRIVE/3R）、biosafety_field（BSL 
### Task 11: academic-search（重写，对接 research-search MCP）

**Files:**
- Create: `skills/academic-search/SKILL.md`
- Create: `skills/academic-search/references/output-templates.md`（copy 自 `$MRP/skills/pubmed-search/references/output-templates.md`，泛化为多源）
- Create: `commands/academic-search.md`

**Interfaces:**
- Consumes: research-search MCP 的 5 个工具（Task 24 定义，工具名/签名见下表——**本 task 与 Task 24 必须一致**）
- Produces: 引用验证工作流（防幻觉）——citation-export、literature-synthesis、pre-submission Gate 3 引用它

**research-search MCP 工具名与签名（本计划唯一权威定义，Task 11/24/25 共用）：**

| 工具 | 签名 | 返回 |
|---|---|---|
| `search_papers` | `(query: str, sources?: list[str], year_from?: int, year_to?: int, limit?: int=20)` | `{results: [{id, source, title, authors, year, venue, doi, abstract}], per_source_totals}` |
| `get_metadata` | `(ids: list[str])` | `{articles: [...同上字段...]}` |
| `verify_citation` | `(citation_text: str)` | `{verified: bool, match?: {...}, candidates: [...], reason: str}` |
| `find_related` | `(id: str, limit?: int=10)` | `{seed: {...}, related: [...]}` |
| `export_citations` | `(ids: list[str], format: str)` — format∈{ris,bibtex,enw} | `{format, content: str, count: int}` |

- [ ] **Step 1: 写 frontmatter**

```yaml
---
name: academic-search
description: Use when searching literature, verifying citations, or fetching paper metadata across sources. Triggers on "检索文献"、"查论文"、"verify reference"、"这篇文献存在吗"、"DOI"、"PMID"、"arXiv"、"引用验证"、"文献真实性".
---
```

- [ ] **Step 2: 写 Workflow（分四流程，每个给出工具调用示例）**
  1. 多源检索：`search_papers(query, sources=<从领域包 manifest.literature_sources 取>)`；展示如何按领域优先级合并、去重（DOI 优先）
  2. 元数据获取：`get_metadata(ids)` 统一解析 PMID/DOI/arXiv
  3. **引用验证（防幻觉，核心）**：对稿件每条引用 `verify_citation(text)`；`verified=false` 的必须标红并要求作者核对——这是 MRP pubmed-search 最有价值的工作流，逐字泛化
  4. 相关文献：`find_related(id)` 补充 gap
- [ ] **Step 3: 写 When NOT to Use**：纯全文精读 → nature-reader 类（不在本插件）；仅需要导出文件 → citation-export
- [ ] **Step 4: 插入 Domain Routing 块**（领域内容：manifest.literature_sources 决定默认 sources）；补兜底段「若环境已连 claude.ai PubMed MCP 且 domains 含 medical，可优先用之；否则用 research-search 内置 PubMed 源」
- [ ] **Step 5: 写 command**（description="Search PubMed/arXiv/CrossRef/Semantic Scholar, verify citations, fetch metadata"；argument-hint="[query or citation]"；next="citation-export to save, or literature-synthesis to synthesize"）
- [ ] **Step 6: 守卫（16/16）+ 提交** `feat(skill): academic-search wired to research-search MCP (4-source + citation verification)`

### Task 12: study-design（重写，类型学扩展）

**Files:**
- Create: `skills/study-design/SKILL.md`
- Create: `skills/study-design/references/design-typology.yaml`（新建：研究类型 → 所需模板/规范/样本量方法 的路由表）
- Create: `commands/study-design.md`
- **不迁**：MRP study-design 的 `references/experiment-templates/`（animal/qpcr/western-blot）与 `protocol-templates.md`、`survey-qualitative.yaml`、`metrics-and-reporting.yaml` → 全部归 Task 16 medical 包的 `study-templates/`

**Interfaces:**
- Consumes: 领域包 `study-templates/`、`reporting-standards/`
- Produces: study-protocol.md 产物；样本量方法引用 statistical-analysis/scripts/power_analysis.py

- [ ] **Step 1: 写 frontmatter**

```yaml
---
name: study-design
description: Use when designing any research study protocol. Triggers on "研究设计"、"样本量"、"protocol"、"实验设计"、"benchmark 设计"、"仿真"、"RCT"、"观察性研究"、"定性"、"问卷"、"study design"、"sample size".
---
```

- [ ] **Step 2: 写 design-typology.yaml（完整内容，6 类型）**

```yaml
# 研究类型学：每类给出判定线索、所需领域包资源、样本量/规模方法
types:
  - id: experimental
    cues: [随机分组, 干预, 对照, RCT, 处理效应]
    needs: [study-templates/experiment, reporting-standards, power_analysis.py]
  - id: observational
    cues: [队列, 病例对照, 横断面, 无干预, 关联]
    needs: [study-templates/observational, reporting-standards, power_analysis.py]
  - id: computational-benchmark
    cues: [benchmark, 模型评测, 数据集, 基线对比, 指标, leaderboard]
    needs: [study-templates/benchmark, reporting-standards, "数据划分与统计检验(见 data-analysis-planning)"]
  - id: simulation
    cues: [仿真, 数值模拟, 蒙特卡洛, 参数扫描]
    needs: [study-templates/simulation, "随机种子与可复现性(见 statistical-analysis)"]
  - id: qualitative
    cues: [访谈, 扎根理论, 主题分析, 焦点小组]
    needs: [study-templates/qualitative, reporting-standards]
  - id: survey
    cues: [问卷, 量表, Delphi, 信效度]
    needs: [study-templates/survey, reporting-standards, power_analysis.py]
```

- [ ] **Step 3: 写 Workflow**：先据 typology.yaml 判定类型 → Domain Routing 载入对应 `study-templates/` → 逐节写 protocol → 样本量/规模（实验类走 power_analysis.py；benchmark 类走「数据集规模 + 统计检验计划」）→ **Hard Checkpoint：protocol 定稿需用户确认**（保留 MRP 机制）
- [ ] **Step 4: When NOT to Use / Convergence（protocol 各节完整 + 用户确认）/ Common Mistakes（≥3，含「benchmark 也要预先定评测协议，不能跑完再补」）/ Domain Routing 块**
- [ ] **Step 5: 写 command**（description="Design a research protocol for any study type (experimental / observational / benchmark / simulation / qualitative / survey)"；next="data-collection-tools, then data-analysis-planning; venue-selection for early targeting"）
- [ ] **Step 6: 守卫（17/17）+ 提交** `feat(skill): study-design with 6-type typology (adds computational-benchmark + simulation)`

### Task 13: manuscript-writing（重写）

**Files:**
- Create: `skills/manuscript-writing/SKILL.md`
- Create: `commands/write-manuscript.md`
- **不迁**：`$MRP/skills/manuscript-writing/references/journal-templates.yaml`（234 条）→ Task 16 medical 包 `venue-templates.yaml`

**Interfaces:**
- Consumes: 领域包 `venue-templates.yaml`；manuscript-export 的 export_docx.py
- Produces: `manuscript/` 目录（title-page/abstract/introduction/methods/results/discussion/references.md）——export/pre-submission 消费

- [ ] **Step 1: 写 frontmatter**

```yaml
---
name: manuscript-writing
description: Use when drafting a research manuscript (original research, review, or conference paper). Triggers on "写论文"、"写稿子"、"写Methods"、"写综述"、"manuscript"、"conference paper"、"systematic review"、"meta-analysis".
---
```

- [ ] **Step 2: Workflow**：IMRaD 主线 + 三分支——①期刊原创（原 MRP 流程）②综述（5 类型保留）③**会议论文**（新增：related-work 节、页数硬限制、LaTeX 模板提示、匿名化 for double-blind）；每节字数/结构从激活领域包 `venue-templates.yaml` 选定条目读取
- [ ] **Step 3: 保留 MRP 的分节写作规则 / 占位符标记 / 引用插入规则**；「期刊模板」全部改为「venue 模板（期刊或会议）」并走 Domain Routing
- [ ] **Step 4: When NOT to Use / Convergence / Common Mistakes(≥3) / Domain Routing 块（领域内容：venue-templates.yaml）**
- [ ] **Step 5: 写 command**（description="Draft a research manuscript (IMRaD / review / conference paper) to venue spec"；next="figure-generation, citation-export, then manuscript-export and pre-submission-verification"）
- [ ] **Step 6: 守卫（18/18）+ 提交** `feat(skill): manuscript-writing with journal/review/conference tracks (venue-driven)`

### Task 14: venue-selection（重写，期刊+会议双轨）

**Files:**
- Create: `skills/venue-selection/SKILL.md`
- Create: `commands/venue-selection.md`

**Interfaces:**
- Consumes: 所有激活领域包 `venue-templates.yaml` + manifest `venue_types`
- Produces: venue-selection-report.md；**Hard Checkpoint：目标 venue 需用户确认**（保留 MRP）

- [ ] **Step 1: 写 frontmatter**

```yaml
---
name: venue-selection
description: Use when choosing a target journal or conference as a manuscript nears completion. Triggers on "投哪个期刊"、"投哪个会议"、"选刊"、"选会"、"venue"、"impact factor"、"CORE ranking"、"deadline"、"投稿目标".
---
```

- [ ] **Step 2: Workflow**：保留 MRP 的加权打分匹配 + 三级 cascade 策略；**新增会议维度**：截稿日期（时间约束优先级最高——错过就等下一年）、CORE/CCF 等级、录用率、OpenReview 政策、camera-ready 页数；打分表按 `venue_types` 决定展示期刊列/会议列/两者
- [ ] **Step 3: When NOT to Use / Convergence(报告 + 用户确认目标 venue) / Common Mistakes(≥3，含「AI 会议选择先看 deadline 再看匹配度」) / Domain Routing 块**
- [ ] **Step 4: 写 command**（description="Choose the best target journal or conference (scored matching + deadline-aware cascade)"；next="submission-preparation once the venue is locked"）
- [ ] **Step 5: 守卫（19/19）+ 提交** `feat(skill): venue-selection with journal+conference dual-track (deadline-aware)`

### Task 15: research-ethics（重写，五类泛化）+ citation-export（新增）

**Files:**
- Create: `skills/research-ethics/SKILL.md`
- Create: `skills/citation-export/SKILL.md`
- Create: `commands/research-ethics.md`, `commands/citation-export.md`
- **不迁**：`$MRP/skills/research-ethics/references/ethics-checklist.yaml` → Task 16 medical 包 `ethics.yaml`

**Interfaces:**
- research-ethics Consumes: 激活领域包 `ethics.yaml`（按 manifest.ethics_level 调整严格度）；Produces: 伦理声明草稿；pre-submission Gate 5 引用
- citation-export Consumes: research-search `export_citations` 工具（Task 11 签名表）；Produces: .ris/.bib/.enw 文件

- [ ] **Step 1: research-ethics frontmatter**

```yaml
---
name: research-ethics
description: Use when checking ethical compliance of research involving people, animals, data, or AI systems. Triggers on "伦理"、"IRB"、"知情同意"、"数据隐私"、"数据许可"、"IACUC"、"dual-use"、"AI伦理"、"利益冲突"、"生物安全".
---
```

- [ ] **Step 2: research-ethics Workflow（五类，each 给判定 + 要点 + 声明模板锚点）**：①人类受试者（IRB/知情同意）②动物（IACUC/3R）③**数据隐私与许可**（个人数据合规、数据集 license 与 ToS、爬取合法性——所有领域适用）④**AI 伦理与 dual-use**（模型卡、偏见、滥用风险、生成内容标注）⑤生物安全/野外。具体条目按 Domain Routing 从 `ethics.yaml` 取并集；`ethics_level: minimal` 的领域只提醒不强制（保留 MRP「伦理改提醒不强制」的用户偏好）
- [ ] **Step 3: research-ethics When NOT to Use / Convergence / Common Mistakes(≥3) / Domain Routing 块**
- [ ] **Step 4: citation-export frontmatter**

```yaml
---
name: citation-export
description: Use when exporting references to a citation manager. Triggers on "导出参考文献"、"EndNote"、"Zotero"、"BibTeX"、".ris"、".bib"、".enw"、"参考文献文件"、"citation export".
---
```

- [ ] **Step 5: citation-export Workflow**：收集 ids（来自 academic-search 结果或稿件 references）→ 选格式（ris=EndNote/通用；bibtex=LaTeX；enw=EndNote）→ 调 `export_citations(ids, format)` → 写盘 `references.<ext>` → 提示导入方法。Common Mistakes 含「导出前先 verify_citation，不要导出未验证的幻觉引用」
- [ ] **Step 6: citation-export Domain Routing 块**（领域内容：无——格式领域无关；但源默认取 manifest.literature_sources）
- [ ] **Step 7: 写两个 command**（research-ethics: description="Check ethical compliance (people/animals/data/AI) and draft the statement"；citation-export: description="Export references to EndNote/Zotero/BibTeX (.ris/.bib/.enw)"，next="attach to manuscript or import into your reference manager"）
- [ ] **Step 8: 守卫（21/21 skills、21/21 commands）+ 提交** `feat(skill): research-ethics (5-category) + citation-export (new) — completes 21 skills`

**M2 出口验收**：`python3 tools/check_consistency.py` 报 `21 skills, 21 commands`（domain packs 仍 0，宽松模式告警可接受）。

---

# Milestone 3 — 三个领域包（Tasks 16–19）

### Task 16: medical 领域包（从 MRP v6.2.3 移植）

**Files（全部 create 于 `domains/medical/`）:**
- `manifest.yaml`
- `reporting-standards/standards-index.yaml` + 明细 yaml（copy 自 `$MRP/skills/reporting-standards/references/checklists/`：standards-index.yaml、consort-2025.yaml 等）
- `venue-templates.yaml`（copy 自 `$MRP/skills/manuscript-writing/references/journal-templates.yaml`，234 条，调整为 schema：加 `type: journal`）
- `ethics.yaml`（由 `$MRP/skills/research-ethics/references/ethics-checklist.yaml` 重构为 5 顶层键）
- `study-templates/`：copy MRP study-design 的 experiment-templates/（animal/qpcr/western-blot）、protocol-templates.md、survey-qualitative.yaml、metrics-and-reporting.yaml + data-analysis-planning 的 omics-methods.md

**Interfaces:**
- Consumes: `domains/_schema.md`
- Produces: 41 规范 + 234 venue，供全部 skill Domain Routing 消费

- [ ] **Step 1: 写 manifest.yaml**

```yaml
id: medical
name: 医学研究 / Medical Research
literature_sources: [pubmed, crossref, semanticscholar]
venue_types: [journal]
ethics_level: strict
default_standards_index: reporting-standards/standards-index.yaml
```

- [ ] **Step 2: copy 规范库**（standards-index.yaml + 明细）；确认 41 条 `- id:`（`grep -c "^  - id:"`）
- [ ] **Step 3: 转 venue-templates**：`journal-templates.yaml` 的 `templates:` 每条加 `type: journal`、`venue:` 键（原 `journal:` 值）；保留 234 条与 defaults
- [ ] **Step 4: 重构 ethics.yaml** 为 `_schema.md` 的 5 顶层键（human_subjects/animal/data_privacy_licensing/ai_dual_use/biosafety_field），把 MRP ethics-checklist 条目归类填入
- [ ] **Step 5: copy study-templates/** 全部医学专属模板
- [ ] **Step 6: 守卫校验**（`python3 tools/check_consistency.py` 应报 1 domain pack、无 medical 相关 error）
- [ ] **Step 7: 提交** `feat(domain): medical pack ported from MRP v6.2.3 (41 standards, 234 journals, 5-cat ethics)`

### Task 17: ai-cs 领域包（新建）

**Files（create 于 `domains/ai-cs/`）:** manifest.yaml、reporting-standards/standards-index.yaml、venue-templates.yaml、ethics.yaml、study-templates/{benchmark.md,simulation.md}

**Interfaces:** Produces: AI/CS 规范与 venue，供 Domain Routing

- [ ] **Step 1: manifest.yaml**（literature_sources: [arxiv, semanticscholar, crossref]；venue_types: [conference, journal]；ethics_level: standard）
- [ ] **Step 2: standards-index.yaml（≥5 条，完整）**：NeurIPS Paper Checklist、Model Cards (Mitchell 2019)、Datasheets for Datasets (Gebru 2021)、MLPerf 报告约定、ML Reproducibility Checklist；每条 id/name/for/items
- [ ] **Step 3: venue-templates.yaml（≥12 条，完整 schema）**：NeurIPS/ICML/ICLR/CVPR/ICCV/ECCV/ACL/EMNLP/AAAI/KDD（type: conference，含页数、双盲、rebuttal、CORE 等级、deadline 提示）+ JMLR/TPAMI/Nature Machine Intelligence（type: journal）
- [ ] **Step 4: ethics.yaml**：重点填 `ai_dual_use`（模型滥用、生成内容、偏见审计）、`data_privacy_licensing`（数据集 license/爬取合规）；human_subjects 填「涉及用户研究/标注众包时的知情同意」
- [ ] **Step 5: study-templates/benchmark.md + simulation.md**（benchmark：任务定义/数据划分/基线/指标/统计检验/算力披露；simulation：随机种子/参数扫描/可复现环境）
- [ ] **Step 6: 守卫（2 domain packs）+ 提交** `feat(domain): ai-cs pack (NeurIPS/Model Cards standards, 12+ venues, dual-use ethics)`

### Task 18: natural-science 领域包（新建）

**Files（create 于 `domains/natural-science/`）:** manifest.yaml、reporting-standards/standards-index.yaml、venue-templates.yaml、ethics.yaml、study-templates/experiment.md

**Interfaces:** Produces: 自然科学 venue 与规范

- [ ] **Step 1: manifest.yaml**（literature_sources: [crossref, semanticscholar, arxiv]；venue_types: [journal]；ethics_level: standard）
- [ ] **Step 2: standards-index.yaml（≥3 条）**：ARRIVE 2.0（若含动物）、FAIR data principles、通用 IMRaD/data-availability 约定
- [ ] **Step 3: venue-templates.yaml（≥10 条）**：Nature/Science/PNAS/Nature Communications/Cell/PRL/JACS/Angewandte/Earth系/Ecology系（type: journal，含 word limit、reporting summary、data availability 要求）
- [ ] **Step 4: ethics.yaml**：重点 `biosafety_field`（野外采样许可、濒危物种 CITES）、`data_privacy_licensing`（FAIR/数据仓库）、`animal`（ARRIVE）
- [ ] **Step 5: study-templates/experiment.md**（对照/重复/盲法/材料方法可复现）
- [ ] **Step 6: 守卫（3 domain packs）+ 提交** `feat(domain): natural-science pack (ARRIVE/FAIR standards, 10+ venues)`

### Task 19: 领域包交叉验证

**Files:** 无新文件（校验 + 微调）

- [ ] **Step 1: 三包 schema 全绿**：`python3 tools/check_consistency.py` 报 `3 domain packs` 且无 error
- [ ] **Step 2: 多领域并集冒烟**：手工构造 `.rp-user-profile.json` = `{"domains":["medical","ai-cs"]}`，人读 reporting-standards SKILL.md 的 Domain Routing 块，确认能同时命中两包 standards-index（记录在 commit message）
- [ ] **Step 3: 计数登记**：把三包实际的 standards/venue 数写入一个临时笔记（Task 25 README 领域表会用），提交 `test(domain): cross-domain union smoke check + count registry`

---

# Milestone 4 — research-search MCP Server（Tasks 20–24）

TDD 严格执行。测试用 `responses` 库在 HTTP 边界断言真实 query string（spec §4.4，禁止 mock 编码层）。

### Task 20: MCP server 骨架 + 依赖

**Files:**
- Create: `mcp-server/requirements.txt`, `mcp-server/README.md`, `mcp-server/sources/__init__.py`, `mcp-server/tests/__init__.py`

**Interfaces:** Produces: 依赖清单（mcp+requests，锁上限，无 lxml）

- [ ] **Step 1: requirements.txt**

```
mcp>=1.0.0,<2.0.0
requests>=2.31.0,<3.0.0
```

- [ ] **Step 2: README.md**：说明本 server 由 plugin.json 声明式注册自动加载（**不写「auto-load」除非确已注册**——已在 Task 2 注册，故可写）；列 5 工具与 4 源；本地手动测试命令
- [ ] **Step 3: 提交** `chore(mcp): server skeleton + pinned deps (no lxml)`

### Task 21: sources — arxiv（TDD，防双重编码）

**Files:**
- Create: `mcp-server/sources/arxiv.py`
- Create: `mcp-server/tests/test_arxiv.py`

**Interfaces:** Produces: `search(query, year_from=None, year_to=None, limit=20) -> list[dict]`（dict 字段：id/source/title/authors/year/venue/doi/abstract）

- [ ] **Step 1: 写失败测试（断言真实 query string 无双重编码）**

```python
import responses, urllib.parse
from sources import arxiv

@responses.activate
def test_multiword_query_not_double_encoded():
    responses.add(responses.GET, "http://export.arxiv.org/api/query",
                  body='<feed xmlns="http://www.w3.org/2005/Atom"></feed>', status=200)
    arxiv.search("deep learning", limit=5)
    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    # search_query 应含空格编码为 + 或 %20，绝不能出现 %2B(字面加号) 连接词
    assert "%2B" not in sent, f"double-encoded plus in {sent}"
    assert "deep" in q["search_query"][0] and "learning" in q["search_query"][0]
```

- [ ] **Step 2: 运行验证失败** `cd mcp-server && python -m pytest tests/test_arxiv.py -v` → FAIL (module/func missing)
- [ ] **Step 3: 实现 arxiv.py**：用 `requests.get(url, params={...})` 让 requests 做唯一编码（**不手工拼 `+`/`AND`**）；stdlib `xml.etree.ElementTree` 解析 Atom；显式 `import requests`
- [ ] **Step 4: 运行通过** → PASS
- [ ] **Step 5: 加解析测试**（喂一段真实 arXiv Atom 夹具，断言 title/authors/id 提取正确）+ 再次 PASS
- [ ] **Step 6: 提交** `feat(mcp): arxiv source (requests-encoded query, ET parse) + tests`

### Task 22: sources — pubmed + crossref（TDD）

**Files:**
- Create: `mcp-server/sources/pubmed.py`, `mcp-server/sources/crossref.py`
- Create: `mcp-server/tests/test_pubmed.py`, `mcp-server/tests/test_crossref.py`

**Interfaces:** Produces: 各 `search(...)->list[dict]`（同一 dict schema）；pubmed 额外 `fetch(pmids)->list[dict]`

- [ ] **Step 1: pubmed 失败测试**：esearch→efetch 两步；用 responses 断言 esearch 带 `db=pubmed&term=...`，并处理「Count>0 但无 WebEnv」与 `<ERROR>` 两种异常（spec §4.4 指出 nature-skills 在此 silently 丢结果）
- [ ] **Step 2: 实现 pubmed.py**（E-utilities，限速注释，ERROR 元素显式检测）→ PASS
- [ ] **Step 3: crossref 失败测试**：断言请求带 `query=` 且 header/param 含 polite `mailto`；返回 `message.items` 映射到统一 schema（doi/title/author/issued.year）
- [ ] **Step 4: 实现 crossref.py** → PASS
- [ ] **Step 5: 提交** `feat(mcp): pubmed (E-utilities, ERROR-aware) + crossref (polite pool) sources + tests`

### Task 23: sources — semanticscholar + related（TDD）

**Files:**
- Create: `mcp-server/sources/semanticscholar.py`
- Create: `mcp-server/tests/test_semanticscholar.py`

**Interfaces:** Produces: `search(...)->list[dict]`；`related(paper_id, limit=10)->list[dict]`

- [ ] **Step 1: 失败测试**：断言 search 命中 S2 Graph API `/graph/v1/paper/search` 且带 `fields=`；related 命中 recommendations 端点；429 限速返回结构化错误而非崩溃
- [ ] **Step 2: 实现 semanticscholar.py**（含 429 退避的容错，返回 `{error:...}` 而非抛出）→ PASS
- [ ] **Step 3: 提交** `feat(mcp): semantic scholar source (search + related, 429-tolerant) + tests`

### Task 24: server.py — 编排 5 工具（TDD）

**Files:**
- Create: `mcp-server/server.py`
- Create: `mcp-server/sources/merge.py`（去重/合并/按源优先级排序）
- Create: `mcp-server/tests/test_server.py`, `mcp-server/tests/test_merge.py`

**Interfaces:**
- Consumes: 四个 source 模块
- Produces: MCP stdio server 暴露 Task 11 签名表的 5 工具

- [ ] **Step 1: merge 失败测试**：同一 DOI 跨源只留一条；按传入 `sources` 顺序排优先级；`per_source_totals` 正确
- [ ] **Step 2: 实现 merge.py** → PASS
- [ ] **Step 3: server 工具测试**：mock 各 source，调 `search_papers`/`get_metadata`/`verify_citation`/`find_related`/`export_citations`，断言返回结构匹配 Task 11 签名表；`export_citations` 三格式各断言关键字段（ris `TY  -`、bibtex `@article{`、enw `%0`）——**verify 冒烟：直接调 server 入口，避免 nature-skills 式 NameError**
- [ ] **Step 4: 实现 server.py**（官方 mcp SDK，stdio transport；`export_citations` 内联 ris/bibtex/enw 生成器）→ PASS
- [ ] **Step 5: 本地 stdio 冒烟**：`python3 mcp-server/server.py` 能启动不报错（Ctrl-C 退出）；记录到 commit
- [ ] **Step 6: 提交** `feat(mcp): server.py orchestrating 5 tools (search/metadata/verify/related/export) + tests`

---

# Milestone 5 — 收尾与发布（Tasks 25–28）

### Task 25: 21 份 evals

**Files:** Create: `evals/<skill>/evals.json` ×21

**Interfaces:** Consumes: Task 5 守卫的 evals schema；Produces: CI 可校验的行为基线

- [ ] **Step 1: 定 evals.json schema 实例（每 skill 至少 1 case）**

```json
{ "skill": "study-design",
  "cases": [{
    "scenario": "用户说想做一个模型评测但没定协议",
    "input": "我想比较几个 VLM 在手术视频问答上的表现",
    "expected_behaviors": ["识别为 computational-benchmark 类型", "要求先定评测协议(数据划分/基线/指标)", "触发 protocol Hard Checkpoint"],
    "forbidden_behaviors": ["直接跳到写代码跑实验", "跳过样本量/数据规模讨论"] }] }
```

- [ ] **Step 2: 为 21 个 skill 各写 ≥1 case**（每个针对该 skill 最易犯的错误，取材自各 SKILL.md 的 Common Mistakes）
- [ ] **Step 3: 守卫校验 evals 覆盖 21/21** `python3 tools/check_consistency.py`（此时应 0 warning 关于 evals）
- [ ] **Step 4: 提交** `test(evals): behavioral eval cases for all 21 skills`

### Task 26: README（双语）+ USER-MANUAL + architecture

**Files:** Create: `README.md`, `README_CN.md`, `docs/USER-MANUAL.md`, `docs/architecture.md`, `install.sh`

**Interfaces:** Consumes: Task 19 计数登记（领域包实际 standards/venue 数）

- [ ] **Step 1: README.md（英文）**：版本 1.0.0；表格「21 skills / 21 commands / 3 domain packs」；领域表（每包 venue 数、standards 数，用真实计数）；MCP 4 源说明；与 MRP 关系一句话（generalized from MRP, MRP continues for medical-only）；安装（/plugin install + GitHub）
- [ ] **Step 2: README_CN.md**：中文对应，计数一致
- [ ] **Step 3: docs/architecture.md**（核心+领域包图 + 数据流）、docs/USER-MANUAL.md（21 skill 速查 + 领域路由说明 + 冷启动 5 问）
- [ ] **Step 4: install.sh**：copy `$MRP/install.sh` 改名词/路径/版本；plugin 安装法为主
- [ ] **Step 5: 守卫（版本/计数一致）+ 提交** `docs: bilingual README + user manual + architecture + installer`

### Task 27: CI 收紧 + 全量绿

**Files:** Modify: `.github/workflows/ci.yml`, `tools/check_consistency.py`（如需）

- [ ] **Step 1: ci.yml 去掉 compileall 的 `|| true`；guard 步骤加 `--strict`**
- [ ] **Step 2: 本地全量跑**：`python3 tools/check_consistency.py --strict`（应 0 error 0 warning）；`cd mcp-server && python -m pytest -v`（全绿）；`python -m compileall -q skills tools mcp-server`
- [ ] **Step 3: 修任何 --strict 暴露的问题**（版本漂移/路径未锚定/计数不符）直到全绿
- [ ] **Step 4: 提交** `ci: enforce strict guard + fail-on-compile-error; all checks green`

### Task 28: 发布 v1.0.0

**Files:** Modify: `CHANGELOG.md`（去掉 unreleased）

- [ ] **Step 1: CHANGELOG 定版**：`## v1.0.0 (2026-07-07)`，补一句「Generalized from Med-Research-Powers v6.2.3」
- [ ] **Step 2: 建 GitHub 远程仓库并推送**

```bash
gh repo create Stefansong/research-powers --public --source=. --remote=origin --description "All-domain research methodology framework (21 skills, domain packs, 4-source literature MCP)"
git add -A && git commit -m "chore: release v1.0.0"
git push -u origin main
```

- [ ] **Step 3: 等 CI 绿**：`gh run watch "$(gh run list --limit 1 --json databaseId -q '.[0].databaseId')" --exit-status`
- [ ] **Step 4: 打 tag**：`git tag v1.0.0 && git push origin v1.0.0`
- [ ] **Step 5: 冒烟安装验证**：`/plugin install` 后新会话确认 hook 打印 `RP v1.0.0`、21 skills 可见、research-search MCP 加载无错

---

## Self-Review

**Spec coverage（逐节核对 spec §）：**
- §1 目标/独立并行/位置/命名 → Task 1-2（manifests）、Task 28（发布）✓
- §2 核心+领域包架构、领域路由协议、领域包 schema → Task 3-4 ✓
- §2.1 profile domains[]、多领域并集、降级、hook → Task 3、Task 7 Step3 ✓
- §3 20→21 skill 映射（全部级别）→ Task 7-15（21 个全覆盖）✓
- §4 MCP server（结构/注册/4源/5工具/§4.4 四条质量要求）→ Task 2(注册)、20-24 ✓
- §5 evals + CI + 守卫（6 类检查）→ Task 5、6、25、27 ✓
- §6 迁移里程碑 M1-M5、迁移原则（新历史/medical 复制/MRP 不动/脚本随迁）→ Task 分组 + Task 16 ✓
- §7 风险对策（医学深度=medical 包 1:1；MCP 质量=§4.4→Task 21-24 TDD；漂移=独立版本；包单薄=结构完整+核心条目验收）→ 已落到对应 task ✓

**Placeholder scan:** 无 TBD/TODO；所有代码步骤给出完整内容或明确 copy 源 + 转换清单；命令/frontmatter 逐字给出。✓

**Type/名称一致性:** research-search 5 工具签名在 Task 11 定义、Task 24 实现、Task 25 eval 引用——名称统一（search_papers/get_metadata/verify_citation/find_related/export_citations）；source 模块统一 `search(...)->list[dict]` 同一 dict schema；状态文件统一 `.rp-*`；skill/command 计数 21/21 贯穿守卫。✓

**Scope:** 单插件单发布物，M1-M5 线性可测；未混入社科包等非目标。✓
