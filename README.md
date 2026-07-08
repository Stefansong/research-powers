# Research-Powers

[English](README.md) | [中文](README_CN.md)

**From hypothesis to publication, in any research field — an AI-enforced research methodology framework that prevents bad science before it happens.**

Research-Powers (RP) is a [Claude Code](https://claude.ai/code) plugin that turns AI agents into rigorous research assistants across medicine, AI/CS/engineering, and the natural sciences. Instead of letting an AI skip the literature review, misuse statistics, ignore reporting standards, or hallucinate references, RP enforces a guided research pipeline with hard checkpoints, a 6-gate pre-submission verification, and a 4-reviewer peer-review simulation — so every manuscript that leaves your desk is audit-ready, whatever field it's in.

Domain-specific knowledge (reporting standards, venue templates, ethics rules) lives in swappable **domain packs**; the 21 core skills stay domain-neutral and route to whichever packs your project needs.

> **Version 1.0.0** · 21 skills · 21 slash commands · 3 domain packs · MIT License · by BTCH Uro AI Lab

---

## At a Glance

| | |
|---|---|
| **Skills** | 21 skills covering the full research pipeline |
| **Slash Commands** | 21 commands (`/rp:<name>`) for direct invocation |
| **Domain Packs** | medical / ai-cs / natural-science — 49 reporting standards and 258 venue templates in total |
| **Literature MCP** | Bundled `research-search` server — 4 sources (PubMed, arXiv, CrossRef, Semantic Scholar), 5 tools |
| **Citation Export** | `.ris` / `.bib` / `.enw` — EndNote, Zotero, BibTeX |
| **Study Designs** | Experimental, observational, computational benchmark, simulation, qualitative, survey — one unified router |
| **Pre-Submission** | 6-gate mandatory verification, claim/citation checking via the MCP |
| **Peer Review** | 4-reviewer simulation with 0–100 quantitative scoring across 8 dimensions |
| **Hard Checkpoints** | 4 approval gates that lock irreversible decisions |
| **Domain Routing** | `.rp-user-profile.json` `domains[]` array — multi-domain projects get the union of requirements |

---

## Why Research-Powers Exists

AI research agents make the same mistakes every time, in every field. RP replaces "best-effort guessing" with enforced workflows:

| Without RP | With RP |
|---|---|
| Jumps straight to analysis | Defines the question and hypothesis first (structured question + FINER) |
| Picks a statistical or evaluation method "that seems right" | A decision tree selects the method based on **verified** assumptions and active domain pack(s) |
| Uses whatever reporting guideline comes to mind | Matches the study type to the correct standard(s) from the active domain pack(s) — union across domains |
| Writes a manuscript and declares "done" | 6-gate verification blocks submission until compliant |
| Fabricates references confidently | The `research-search` MCP auto-verifies every citation across 4 sources |
| Reports a headline number with no uncertainty | Requires effect size / confidence interval / equivalent uncertainty reporting |
| Splits AI/ML data randomly | Enforces leakage-safe splits and flags missing external validation |
| Ignores ethics until asked | Checks IRB/IACUC, consent, data privacy, dual-use, and COI up front |

**Core philosophy — enforced workflows, not suggestions:**

1. **Define before design** — a structured question and hypothesis before any protocol.
2. **Plan before execute** — a Statistical/Analysis Plan (SAP) before any test or run.
3. **Verify before submit** — 6-gate pre-submission check against the active domain pack's standards.
4. **Domain-neutral core, domain-specific packs** — the pipeline logic never changes; only the standards, venues, and ethics rules loaded from `domains/` do.

---

## Quick Start

### Install as a Claude Code plugin (recommended)

```bash
git clone https://github.com/Stefansong/research-powers
cd research-powers
```

In Claude Code:

```
/plugin install ./research-powers
```

Or, once pushed to GitHub:

```
/plugin install https://github.com/Stefansong/research-powers
```

The plugin path is the only install method that also enables the session-start hook (auto-discovery, domain routing, and cold-start questions).

### Interactive installer (alternative)

```bash
git clone https://github.com/Stefansong/research-powers
cd research-powers
./install.sh
```

The installer detects your platform, offers three methods (plugin / copy / symlink), and checks Python dependencies for the bundled scripts and MCP server.

### Verify

Start a new Claude Code session and try:

```
/rp:using-rp
```

Or simply say *"I want to design a benchmark study for my new vision model"* or *"帮我设计一个 AI 辅助诊断的研究"* — RP routes to the correct skill automatically.

### Your first project

```
You:  "I want to study whether a transformer model improves early sepsis detection from ICU vitals"

RP:   Using research-question-formulation to define the question + hypothesis
      → literature-synthesis to search PubMed + arXiv + CrossRef + Semantic Scholar
      → study-design (computational-benchmark) to design the validation study
      → venue-selection to pick the target journal/conference
      → data-analysis-planning to write the analysis plan
      → … (full pipeline, with a checkpoint after every step)
```

On first use, RP asks which research domain(s) apply (medical / ai-cs / natural-science / other) and saves the answer to `.rp-user-profile.json` — this drives which domain pack(s) get loaded for every downstream skill.

---

## The Pipeline

```
research-question-formulation → literature-synthesis → study-design → venue-selection →
data-analysis-planning → data-collection-tools → [you collect data] →
statistical-analysis → figure-generation →
manuscript-writing → manuscript-export → pre-submission-verification →
submission-preparation → [submit] → revision-response
```

- **`study-design`** is a unified router covering experimental, observational, computational-benchmark, simulation, qualitative, and survey/Delphi designs.
- **`venue-selection`** covers journals *and* conferences (CORE ranking, deadlines, OpenReview policy where relevant).
- Auxiliary skills — `academic-search`, `citation-export`, `reporting-standards`, `peer-review-simulation`, `research-ethics`, `team-collaboration` — are callable at any point in the pipeline, not just at one fixed stage.

### Hard Checkpoints (cannot be skipped)

Four decisions are irreversible in real research. RP locks them behind **explicit** user approval — "no response" never counts as approval:

| # | Checkpoint | When | What gets locked | Why it matters |
|---|---|---|---|---|
| HC #1 | **`study-protocol.md`** | After `study-design` | Study type, primary outcome | Changing the primary outcome later = outcome switching = research misconduct |
| HC #2 | **`analysis-plan.md`** | After `data-analysis-planning` | Analysis methods, strategy | The core anti-p-hacking mechanism; deviations must be documented |
| HC #3 | **`venue-selection-report.md`** | After `venue-selection` | Target journal/conference, format specs | Downstream writing and formatting depend on this choice |
| HC #4 | **`submission-readiness-report.md`** | After `pre-submission-verification` | Submission readiness | All 6 gates must pass before submission |

See `docs/architecture.md` for the full data-flow diagram and `docs/USER-MANUAL.md` for the checkpoint protocol and confirmation rules.

---

## The 21 Skills

Skills auto-trigger from natural-language intent — you do not need to memorize commands. They are grouped below by pipeline stage.

### Question

| Skill | Use it when… |
|-------|--------------|
| **research-question-formulation** | A vague idea needs a clear question + hypothesis (FINER; PICO for clinical work). |

### Literature

| Skill | Use it when… |
|-------|--------------|
| **literature-synthesis** | Searching and synthesizing literature; finding the research gap (PRISMA flow + gap map). |
| **academic-search** | Searching PubMed/arXiv/CrossRef/Semantic Scholar directly, or verifying a citation's authenticity. |
| **citation-export** | Exporting found references to EndNote (`.enw`), Zotero (`.ris`), or BibTeX (`.bib`). |

### Design

| Skill | Use it when… |
|-------|--------------|
| **study-design** | Designing any protocol — experimental / observational / benchmark / simulation / qualitative / survey (one router). |
| **venue-selection** | Choosing a target journal or conference (scored matching + tiered strategy). |

### Data

| Skill | Use it when… |
|-------|--------------|
| **data-collection-tools** | Generating annotation templates, questionnaires, scraping/inference scripts, or instrument logs from the protocol. |

### Analysis

| Skill | Use it when… |
|-------|--------------|
| **data-analysis-planning** | Writing the analysis plan **before** any test runs (prerequisite for statistical-analysis). |
| **statistical-analysis** | Executing the analysis on real data (requires a completed analysis plan). |

### Figures

| Skill | Use it when… |
|-------|--------------|
| **figure-generation** | Producing publication-quality figures (venue styles, ≥300 DPI, colorblind-safe). |

### Writing

| Skill | Use it when… |
|-------|--------------|
| **manuscript-writing** | Drafting original research, a review, or a conference paper to the target venue's spec. |
| **manuscript-export** | Exporting Markdown → venue-formatted `.docx`. |

### Submission

| Skill | Use it when… |
|-------|--------------|
| **reporting-standards** | Matching the study type to the correct guideline(s) and checking compliance. |
| **peer-review-simulation** | Simulating peer review (4 reviewers + 8-dimension scoring) before submission. |
| **pre-submission-verification** | **MANDATORY** 6-gate final check — all gates must pass to submit. |
| **submission-preparation** | Writing the cover letter and submission-system guidance (ScholarOne / Editorial Manager / OpenReview / CMT). |
| **revision-response** | Planning the revision strategy and drafting the point-by-point rebuttal. |

### Ethics & Meta

| Skill | Use it when… |
|-------|--------------|
| **research-ethics** | Checking IRB/IACUC, consent, data privacy/licensing, AI ethics & dual-use, biosafety; drafting the ethics statement. |
| **team-collaboration** | A project benefits from multi-agent parallel work on independent subtasks. |
| **using-research-powers** | The orchestrator — routing, domain routing, checkpoints, pipeline state, user memory. |
| **writing-rp-skills** | Creating, testing, or improving an RP skill or domain pack. |

---

## The 21 Slash Commands

Every skill is reachable in plain language; commands give a direct entry point via `/rp:<command>`.

| Command | Invokes | What it does |
|---------|---------|---------------|
| `/rp:research-question-formulation` | research-question-formulation | Turn a vague idea into a question + hypothesis |
| `/rp:literature-synthesis` | literature-synthesis | Multi-source literature search & synthesis (PRISMA + gap map) |
| `/rp:academic-search` | academic-search | Search PubMed/arXiv/CrossRef/Semantic Scholar; verify citations |
| `/rp:citation-export` | citation-export | Export references to `.ris` / `.bib` / `.enw` |
| `/rp:study-design` | study-design | Design a protocol for any study type |
| `/rp:venue-selection` | venue-selection | Choose the best target journal or conference |
| `/rp:data-collection-tools` | data-collection-tools | Generate annotation tools, CRFs, or scripts from the protocol |
| `/rp:data-analysis-planning` | data-analysis-planning | Write the analysis plan before execution |
| `/rp:statistical-analysis` | statistical-analysis | Execute the planned analysis |
| `/rp:figure-generation` | figure-generation | Publication-quality figures |
| `/rp:write-manuscript` | manuscript-writing | Draft the manuscript (IMRaD / review / conference paper) |
| `/rp:manuscript-export` | manuscript-export | Convert Markdown → venue-formatted `.docx` |
| `/rp:reporting-standards` | reporting-standards | Match study type to its reporting guideline(s) |
| `/rp:peer-review-simulation` | peer-review-simulation | Simulate peer review (4 reviewers + scoring) |
| `/rp:pre-submission-verification` | pre-submission-verification | **MANDATORY** 6-gate pre-submission check |
| `/rp:submission-preparation` | submission-preparation | Cover letter + submission-system guidance |
| `/rp:revision-response` | revision-response | Revision strategy + point-by-point response |
| `/rp:research-ethics` | research-ethics | Ethics compliance check + statement |
| `/rp:team-collaboration` | team-collaboration | Multi-agent parallel research tasks |
| `/rp:using-rp` | using-research-powers | Orchestrator — routing, domain packs, pipeline & checkpoints |
| `/rp:writing-rp-skills` | writing-rp-skills | Create, test, or improve an RP skill/domain pack |

---

## Domain Packs

RP's core (21 skills) is domain-neutral; domain-specific knowledge — reporting standards, venue templates, ethics rules — lives under `domains/<id>/` and is loaded at runtime based on the user's profile.

| Pack | Standards | Venues |
|------|-----------|--------|
| **medical** | 41 | 234 |
| **ai-cs** | 5 | 14 |
| **natural-science** | 3 | 10 |
| **Total** | **49** | **258** |

### Domain Routing

1. `.rp-user-profile.json` holds a `"domains"` array — multi-select (e.g. `["medical", "ai-cs"]` for a medical-AI researcher).
2. Each pack has a `manifest.yaml` declaring its `literature_sources`, `venue_types`, and `ethics_level` (`strict` / `standard` / `minimal`).
3. Skills that need domain content read `${CLAUDE_PLUGIN_ROOT}/domains/<id>/...` for every active domain and take the **union** — e.g. a medical-AI manuscript is checked against both the medical pack's TRIPOD+AI-family standards and the ai-cs pack's NeurIPS-style checklist.
4. If a domain isn't covered, skills fall back to built-in generic guidance and point to `domains/_schema.md` for contributing a new pack.

See `docs/USER-MANUAL.md` for the full domain-routing walkthrough and `docs/architecture.md` for the data-flow diagram.

---

## `research-search` MCP Server

RP bundles a declaratively registered MCP server (`mcp-server/server.py`, auto-loaded via `plugin.json`) that powers `academic-search`, `literature-synthesis`, and citation verification in `pre-submission-verification`.

### 4 Sources

| Source | Coverage |
|--------|----------|
| **PubMed** | Biomedical literature (NCBI E-utilities) |
| **arXiv** | CS / physics / math preprints |
| **CrossRef** | Cross-field DOI resolution and metadata |
| **Semantic Scholar** | Citation graph, related-paper discovery |

### 5 Tools

| Tool | Purpose |
|------|---------|
| `search_papers` | Multi-source search, merged and ranked by the active domain pack's source priority |
| `get_metadata` | Resolve PMID / DOI / arXiv ID to full metadata |
| `verify_citation` | Verify a citation is real (anti-hallucination) |
| `find_related` | Snowball search from a seed paper via the citation graph |
| `export_citations` | Export to `.ris` / `.bib` / `.enw`, used by `citation-export` |

---

## Relationship to Med-Research-Powers

Generalized from Med-Research-Powers (MRP); MRP continues independently for medical-only workflows. The `medical` domain pack in RP carries MRP's reporting standards and venue templates forward as a copy, not a live link — the two projects evolve separately from here.

---

## Documentation

- `docs/architecture.md` — core + domain-pack architecture, data flow, MCP integration
- `docs/USER-MANUAL.md` — 21-skill quick reference, domain routing, cold-start questions, `/rp:` commands

## License

MIT — see [LICENSE](LICENSE).
