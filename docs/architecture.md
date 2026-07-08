# Architecture

Research-Powers (RP) v1.0.0 is built on one principle: **the 21 skills are domain-neutral process logic; all domain-specific knowledge lives in `domains/` as pure data.** Adding a new field of research means adding a folder under `domains/` — zero changes to any of the 21 skills.

## Core + Domain-Pack Architecture

```mermaid
graph TD
    subgraph Core["Core (domain-neutral)"]
        H[hooks/session-start.sh] --> UP[".rp-user-profile.json<br/>domains[]"]
        SK["21 skills<br/>(skills/*/SKILL.md)"]
        CMD["21 commands<br/>(commands/*.md, /rp:*)"]
        CMD --> SK
        SK --> ORCH[using-research-powers<br/>orchestrator]
    end

    subgraph Domains["Domain Packs (domains/*/)"]
        MED["medical<br/>41 standards / 234 venues"]
        AICS["ai-cs<br/>5 standards / 14 venues"]
        NAT["natural-science<br/>3 standards / 10 venues"]
    end

    subgraph MCP["research-search MCP server"]
        SRV[mcp-server/server.py] --> PM[PubMed]
        SRV --> AX[arXiv]
        SRV --> CR[CrossRef]
        SRV --> SS[Semantic Scholar]
    end

    UP -->|"domains[] selects packs<br/>(union if multiple)"| ORCH
    ORCH -->|"reads manifest.yaml,<br/>standards-index.yaml,<br/>venue-templates.yaml,<br/>ethics.yaml"| Domains
    SK -->|"academic-search,<br/>literature-synthesis,<br/>pre-submission-verification"| SRV
```

- **Core** — `skills/` (21 domain-neutral SKILL.md packages) and `commands/` (21 thin routers, one per skill, invoked as `/rp:<command>`) never reference a specific field. `using-research-powers` is the orchestrator: it reads `.rp-user-profile.json`, resolves which domain pack(s) are active, and routes every other skill's domain lookups through them.
- **Domain packs** (`domains/medical/`, `domains/ai-cs/`, `domains/natural-science/`) are pure YAML/Markdown data: `manifest.yaml` (id, literature source priority, venue types, ethics level), `reporting-standards/standards-index.yaml`, `venue-templates.yaml`, `ethics.yaml`, and an optional `study-templates/`. `domains/_schema.md` documents this contract for anyone contributing a new pack. `tools/check_consistency.py` validates that every pack has the 4 required files and that YAML parses.
- **`research-search` MCP server** (`mcp-server/server.py`) is declared in `.claude-plugin/plugin.json`'s `mcpServers` block, so Claude Code starts it automatically — no manual registration step. It fans out to 4 literature sources and exposes 5 tools (`search_papers`, `get_metadata`, `verify_citation`, `find_related`, `export_citations`); see `mcp-server/README.md` for the tool contract.

## Data Flow

### 1. Skill → domain routing → domain pack

```
User message
  → using-research-powers (1% Rule: any research-related intent invokes a skill)
      → reads .rp-user-profile.json → domains: ["medical", "ai-cs"]  (example: a medical-AI researcher)
      → for each active domain <id>:
            reads domains/<id>/manifest.yaml
              (literature_sources, venue_types, ethics_level)
      → downstream skill (e.g. reporting-standards) reads
            domains/<id>/reporting-standards/standards-index.yaml
        for every active <id> and takes the UNION
              e.g. medical's TRIPOD+AI-family standards ∪ ai-cs's NeurIPS-style checklist
      → if a domain isn't covered by any active pack:
            fall back to the skill's built-in generic guidance,
            point the user to domains/_schema.md to contribute a pack
```

Every domain lookup is anchored with `${CLAUDE_PLUGIN_ROOT}/domains/<id>/...` (enforced by the consistency guard) so it resolves correctly regardless of the plugin's install location.

### 2. `academic-search` → `research-search` MCP → 4 sources

```
academic-search skill (or literature-synthesis / pre-submission-verification calling it)
  → invokes the research-search MCP tool appropriate to the task:
        search_papers(query, sources?, filters?)
          → fans out to the active domain pack's literature_sources
            in priority order (e.g. medical: pubmed → crossref → semanticscholar;
                                ai-cs: arxiv → semanticscholar → crossref)
          → each source module (sources/pubmed.py, arxiv.py, crossref.py,
            semanticscholar.py) calls its own API
          → sources/merge.py deduplicates and merges results
          → one source failing (HTTPError / typed error / error-shaped dict)
            never fails the whole call — errors are isolated per source
        verify_citation(citation_text)
          → checks the citation is real (anti-hallucination); used directly by
            pre-submission-verification's Gate 3 (Claim Verification)
        get_metadata(ids) / find_related(id) / export_citations(ids, format)
          → metadata resolution, citation-graph traversal, and .ris/.bib/.enw
            export respectively (export_citations backs the citation-export skill)
  → results flow back into the calling skill's report to the user
```

## Pipeline Overview

```
research-question-formulation → literature-synthesis → study-design → venue-selection →
data-analysis-planning → data-collection-tools → [user collects data] →
statistical-analysis → figure-generation →
manuscript-writing → manuscript-export → pre-submission-verification →
submission-preparation → [submit] → revision-response
```

4 Hard Checkpoints (`study-protocol.md`, `analysis-plan.md`, `venue-selection-report.md`, `submission-readiness-report.md`) lock irreversible decisions; auxiliary skills (`academic-search`, `citation-export`, `reporting-standards`, `peer-review-simulation`, `research-ethics`, `team-collaboration`) are callable at any pipeline stage. Full checkpoint/confirmation rules are in `docs/USER-MANUAL.md`.

## Consistency Guard

`tools/check_consistency.py` enforces the architecture stays coherent as the project grows:

1. **Version single-source** — `plugin.json`'s `version` is authoritative; `marketplace.json` and every doc (`README.md`, `README_CN.md`, `install.sh`, `docs/USER-MANUAL.md`, `docs/architecture.md`) must match it, with no stray `x.y.z` version strings.
2. **Counts** — skills == commands (21 == 21); README's `"<N> skills"` claim must match the skill count on disk.
3. **SKILL.md frontmatter** — `name` matches the directory, `description` ≤ 200 chars and starts with "Use when", and any plugin-file reference is `${CLAUDE_PLUGIN_ROOT}`-anchored.
4. **Domain pack schema** — each of the 3 packs has all 4 required files and valid manifest fields.
5. **Evals coverage** — every skill has a schema-valid `evals/<skill>/evals.json`.

Run it from the repo root: `python3 tools/check_consistency.py`.
