# Research Powers MCP Server

This MCP (Model Context Protocol) server is declaratively registered via the plugin's `plugin.json` mcpServers block, enabling Claude Code to automatically load it on startup.

## Tools

The server exposes the following 5 tools:

1. **search_papers** — Search academic papers across integrated sources
2. **get_metadata** — Retrieve detailed metadata for papers
3. **verify_citation** — Verify and normalize citations
4. **find_related** — Find related papers and citations
5. **export_citations** — Export citations in multiple formats

## Data Sources

The server integrates with 4 primary sources:

1. **PubMed E-utilities** — Biomedical literature indexing
2. **arXiv** — Preprints in computer science, physics, and related fields
3. **CrossRef** — Academic metadata and DOI resolution
4. **Semantic Scholar** — AI-powered research paper indexing

## Local Manual Test

To test the server locally:

```bash
python3 mcp-server/server.py
```

This starts the MCP server in stdio mode and can be invoked by Claude Code for local development and debugging.
