# Research-Powers v1.0 设计文档

> 日期：2026-07-07 · 作者：Stefan (BTCH Uro AI Lab) + Claude
> 状态：已确认（用户逐节批准）

## 1. 目标与定位

把 Med-Research-Powers (MRP v6.2.3) 泛化为一个**全领域科研方法论框架** Research-Powers：

- **独立新项目**：新仓库 `Stefansong/research-powers`，与 MRP 并行维护，互不引用；MRP 仓库不动一行。
- **领域覆盖（v1）**：医学（medical）、AI/CS/工程（ai-cs）、自然科学（natural-science）。社科/心理等作为后续领域包。
- **位置**：`~/Desktop/research-powers/`；插件名 `research-powers`；命令前缀 `/rp:`。
- **v1 范围**：21 个 skill 泛化 + 自带四源 MCP 文献检索 + per-skill evals + .ris/.bib/.enw 引用导出 + marketplace 展示元数据 + 一致性守卫 CI。一步到位，不分两轮。

### 非目标（v1 不做）

- 社科/心理/经济领域包（结构预留，内容不做）
- 从 MRP 到 research-powers 的用户状态自动迁移工具
- Web UI / 非 Claude Code 平台适配（Codex 等）

## 2. 架构：核心 + 领域包（方案 A，已确认）

**原则**：skill = 领域中立的流程逻辑；domains/ = 纯数据领域包（YAML/MD）；运行时按用户 profile 路由。加新领域 = 加一个文件夹，21 个 skill 零改动。

```
research-powers/
├── .claude-plugin/
│   ├── plugin.json              # v1.0.0；SessionStart hooks + mcpServers 声明式注册
│   └── marketplace.json         # 含 interface 元数据（displayName/icon/defaultPrompt）
├── commands/                    # 21 个 thin router（/rp:study-design 等）
├── skills/                      # 21 个领域中立 skill（结构沿用 MRP：SKILL.md + references/ + scripts/）
├── domains/
│   ├── _schema.md               # 领域包结构约定（贡献指南）
│   ├── medical/                 # 从 MRP v6.2.3 移植（复制，不引用）
│   ├── ai-cs/                   # 新建
│   └── natural-science/         # 新建
├── mcp-server/                  # research-search 四源检索
├── evals/<skill>/evals.json     # 每 skill ≥1 场景
├── hooks/session-start.sh
├── tools/check_consistency.py
├── .github/workflows/ci.yml
├── docs/ (architecture.md, USER-MANUAL.md, specs/)
├── README.md / README_CN.md / CHANGELOG.md / LICENSE (MIT) / install.sh
└── .gitignore                   # 含 Python 全套忽略（学 nature-skills 反面教训）
```

### 2.1 领域路由协议（唯一新机制）

1. `.rp-user-profile.json` 含 `"domains": ["medical", "ai-cs"]`——**数组，可多选**。医学 AI 研究者 = medical + ai-cs，规范取并集（TRIPOD-LLM 与 NeurIPS checklist 都检查）。
2. 每个领域包根有 `manifest.yaml`：
   ```yaml
   id: medical
   name: 医学研究 / Medical Research
   literature_sources: [pubmed, crossref, semanticscholar]   # 优先级序
   venue_types: [journal]            # ai-cs 为 [conference, journal]
   ethics_level: strict              # strict | standard | minimal
   default_standards_index: reporting-standards/standards-index.yaml
   ```
3. Skill 需要领域内容（规范/venue/伦理/实验模板）时，读 `${CLAUDE_PLUGIN_ROOT}/domains/<d>/...`，多领域取并集。
4. 降级：领域未覆盖 → 用 skill 内置通用指引，并提示可按 `_schema.md` 贡献领域包。
5. session-start hook 输出已激活的领域包与项目状态（`.rp-state.json`，机制同 MRP）。

### 2.2 领域包目录 schema（`_schema.md` 的内容约定）

```
domains/<id>/
├── manifest.yaml                # 必需
├── reporting-standards/         # 必需：standards-index.yaml + 详细 checklist
├── venue-templates.yaml         # 必需：期刊/会议格式库
├── ethics.yaml                  # 必需：该领域伦理审查要点
└── study-templates/             # 可选：实验/研究设计模板
```

`tools/check_consistency.py` 对每个领域包做 schema 校验（4 必需项存在、YAML 可解析）。

## 3. Skill 清单（20 → 21）

| # | research-powers skill | 源自 MRP | 改动级别 | 说明 |
|---|---|---|---|---|
| 1 | using-research-powers | using-med-research-powers | 重写 | 编排器：路由表 + 领域路由协议 + Checkpoint/Fast-track 机制（保留） |
| 2 | research-question-formulation | 同名 | 中改 | 通用「变量-关系-语境」框架 + FINER；PICO 作为医学分支保留 |
| 3 | literature-synthesis | 同名 | 中改 | PRISMA 流程保留；数据库优先级从领域包 manifest 读取 |
| 4 | academic-search | pubmed-search | 重写 | 对接 research-search MCP 四源；引用验证（防幻觉）工作流保留并泛化 |
| 5 | study-design | 同名 | 重写 | 类型学扩展：实验 / 观察 / **计算基准（benchmark）** / **仿真** / 定性 / 问卷；医学专属模板移入领域包 |
| 6 | data-collection-tools | 同名 | 中改 | CRF→通用：标注表 / 问卷 / 爬虫脚本 / 仪器日志模板 |
| 7 | data-analysis-planning | 同名 | 轻改 | 统计决策树本就通用；omics 内容移入 medical 包 |
| 8 | statistical-analysis | 同名 | 轻改 | 脚本（analysis_template/assumption_tests/power_analysis.py）原样带走 |
| 9 | figure-generation | 同名 | 轻改 | pub_style.py 保留；期刊配色从领域包 venue-templates 读 |
| 10 | manuscript-writing | 同名 | 重写 | IMRaD + 综述类型保留；期刊模板改由领域包提供；新增会议论文（LaTeX 模板提示）分支 |
| 11 | manuscript-export | 同名 | 轻改 | export_docx.py 保留；family 增加 IEEE/ACM |
| 12 | citation-export **（新增）** | — | 新建 | .ris/.bib/.enw 导出（EndNote/Zotero/BibTeX），调 MCP export_citations |
| 13 | venue-selection | journal-selection | 重写 | 期刊+会议双轨；AI/CS 维度：截稿期、CORE 等级、OpenReview 政策 |
| 14 | reporting-standards | 同名 | 中改 | 匹配逻辑保留；标准索引按领域包分治 |
| 15 | research-ethics | 同名 | 重写 | 泛化五类：人类受试者 / 动物 / 数据隐私与许可 / AI 伦理与 dual-use / 生物安全；按领域包 ethics_level 细化 |
| 16 | peer-review-simulation | 同名 | 轻改 | 4 reviewer 保留；ai-cs 领域追加「复现性 reviewer」 |
| 17 | pre-submission-verification | 同名 | 轻改 | 6-gate 机制原样保留；Gate 1 走领域包规范 |
| 18 | revision-response | 同名 | 极轻 | 审计为 0 医学耦合，仅改名/术语 |
| 19 | submission-preparation | 同名 | 中改 | ScholarOne/EM 保留 + OpenReview/CMT（AI 会议） |
| 20 | team-collaboration | 同名 | 极轻 | 近乎原样 |
| 21 | writing-rp-skills | writing-mrp-skills | 中改 | + 领域包贡献指南（对应 _schema.md） |

**保留的核心机制**（MRP 已验证，全部继承）：1% Rule、Read-before-acting、Checkpoint 报告、4 个 Hard Checkpoint（protocol / SAP / venue / pre-submission）、6-gate、Fast-track、`.rp-state.json` 状态机、`.rp-user-profile.json`。

## 4. `research-search` MCP Server

### 4.1 结构与注册

```
mcp-server/
├── server.py                    # MCP stdio server（官方 python mcp SDK）
├── sources/{pubmed,arxiv,crossref,semanticscholar}.py
├── requirements.txt             # mcp、requests——版本锁定；不引入 lxml（stdlib ElementTree）
└── tests/                       # pytest
```

`plugin.json` 声明式注册（nature-skills 的失败点 #1 是没做这一步）：

```json
"mcpServers": {
  "research-search": {
    "command": "python3",
    "args": ["${CLAUDE_PLUGIN_ROOT}/mcp-server/server.py"]
  }
}
```

### 4.2 数据源

| 源 | API | 领域 | 鉴权 |
|---|---|---|---|
| pubmed | NCBI E-utilities | 医学/生物 | 免费无 key（限速 3 req/s） |
| arxiv | arXiv Atom API | AI/CS/物理 | 免费 |
| crossref | CrossRef REST | 全领域 DOI 权威 | 免费（polite pool: mailto） |
| semanticscholar | S2 Graph API | 引用网络/推荐 | 免费层 |

### 4.3 工具（5 个）

1. `search_papers(query, sources?, filters?)` — 多源并查，按领域包 manifest 的源优先级排序合并
2. `get_metadata(ids)` — PMID / DOI / arXiv ID 统一解析
3. `verify_citation(citation_text)` — 引用真实性验证（MRP 防幻觉工作流的泛化）
4. `find_related(id)` — S2 引用网络找相关文献
5. `export_citations(ids, format)` — ris / bibtex / enw，供 citation-export skill 调用

### 4.4 质量要求（直接针对 nature-skills 的三处翻车）

- 测试**不得 mock 掉 URL 编码层**（nature-skills 的 arXiv 双重编码 bug 正是被 mock 藏住的）；用 responses/夹具在 HTTP 边界断言真实 query string
- 每个 CLI/entry 函数至少一个冒烟测试（其 `nature_citation.py` 的 NameError 一个冒烟测试就能抓住）
- 依赖锁定上限；不声明用不到的包
- 兜底策略：若环境已连 claude.ai PubMed MCP，academic-search skill 优先用它；否则用内置 E-utilities

## 5. 评测与 CI

- **evals**：`evals/<skill>/evals.json`，schema：`{scenario, input, expected_behaviors[], forbidden_behaviors[]}`；每 skill ≥1 条；CI 校验 schema 与 21/21 覆盖率
- **守卫** `tools/check_consistency.py`（MRP v6.2.3 版扩展）：
  - 版本字符串单源（plugin.json 为准，检查 README/hook/install/docs）
  - 计数断言：21 skills / 21 commands / 3 domains / 各领域包规范数与 venue 数 = 文档声称值
  - `${CLAUDE_PLUGIN_ROOT}` 路径守卫（所有 SKILL.md 中脚本引用）
  - 领域包 schema 校验（manifest + 3 必需文件/目录）
- **CI**（GitHub Actions）：守卫 + JSON/YAML lint + pytest（mcp-server）+ compileall + evals 校验

## 6. 迁移与里程碑

| 里程碑 | 内容 | 验收 |
|---|---|---|
| M1 骨架 | 目录、manifests、hooks、.gitignore、守卫、CI、_schema.md | 插件可安装、CI 绿 |
| M2 Skill 泛化 | 2 极轻 + 6 轻改 + 6 中改 + 6 重写 + 1 新增 = 21（见 §3 映射表） | 21 skills + 21 commands 就位、守卫通过 |
| M3 领域包 | medical（移植 MRP v6.2.3）→ ai-cs → natural-science | 3 包过 schema 校验 |
| M4 MCP server | 四源 + 5 工具 + 测试 | pytest 绿；本地 stdio 冒烟通过 |
| M5 收尾 | 21 份 evals、README 中英、USER-MANUAL、GitHub 发布 tag v1.0.0 | 全部 CI 绿、发布完成 |

**迁移原则**：
- 新仓库全新 git 历史（不携带 MRP 历史）
- medical 领域包内容从 MRP v6.2.3 **复制**（非引用），两项目此后独立演进
- MRP 全程不动；用户（Stefan）可在医学项目继续用 MRP，新项目/跨领域项目用 research-powers
- 领域无关脚本（export_docx.py、pub_style.py、统计三脚本）原样带走，仅改文档中的路径前缀

## 7. 风险与对策

| 风险 | 对策 |
|---|---|
| Skill 泛化后丢失医学深度 | medical 领域包 1:1 移植 MRP 内容；泛化只动流程措辞，不动医学数据 |
| MCP server 重蹈 nature-skills 覆辙 | §4.4 四条硬性质量要求 + CI 强制 pytest |
| 双项目维护漂移 | 两项目独立版本、独立 CHANGELOG；不做跨仓库同步承诺（明确的产品决策） |
| ai-cs / natural-science 包内容单薄 | v1 以「结构完整 + 核心条目」为验收线（如 ai-cs 先覆盖 NeurIPS/ICML/CVPR/ACL + Model Cards/Datasheets），后续版本增量充实 |
