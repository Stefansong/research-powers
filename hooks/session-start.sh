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
