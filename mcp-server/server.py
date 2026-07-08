"""research-search MCP server: orchestrates the 4 literature sources
(arxiv/pubmed/crossref/semanticscholar) behind 5 MCP tools.

Design note (Task 24 brief): every tool is a plain, top-level function --
``search_papers``, ``get_metadata``, ``verify_citation``, ``find_related``,
``export_citations`` -- fully importable and callable *without* starting the
MCP stdio transport. ``build_server()`` wires those plain functions onto a
``FastMCP`` app (the official ``mcp`` SDK's ``@app.tool()`` decorator
registers a tool but returns the original function unchanged, so this is not
a duplicate implementation -- just registration). The transport itself is
only started under ``if __name__ == "__main__"``. This means a NameError or
typo inside a tool body is caught by a direct unit test on the function,
never hidden behind an unexercised transport layer.

Error tolerance across sources (see sources/merge.py and each source
module's docstring for the full rationale) -- a source call can fail in one
of three shapes:
  1. arxiv.py / crossref.py raise ``requests.HTTPError``.
  2. pubmed.py raises a typed ``PubMedError``.
  3. semanticscholar.py *returns* ``{"error": ...}`` (a dict, not a list).
Every fan-out in this module wraps each source call in its own
``try/except Exception`` and lets merge.py's "non-list is an error" check
handle shape (3) -- one source failing never fails the whole tool call.
"""

import re
from difflib import SequenceMatcher

from mcp.server.fastmcp import FastMCP

import converters
from sources import arxiv, crossref, merge, pubmed, semanticscholar

SERVER_NAME = "research-search"

DEFAULT_SOURCE_ORDER = ["pubmed", "arxiv", "crossref", "semanticscholar"]

SOURCE_MODULES = {
    "pubmed": pubmed,
    "arxiv": arxiv,
    "crossref": crossref,
    "semanticscholar": semanticscholar,
}

TITLE_MATCH_THRESHOLD = 0.85

_PMID_RE = re.compile(r"^\d+$")
_DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)
_ARXIV_NEW_ID_RE = re.compile(r"^\d{4}\.\d{4,5}(v\d+)?$")
_ARXIV_OLD_ID_RE = re.compile(r"^[a-zA-Z.\-]+/\d{7}(v\d+)?$")

_DOI_IN_TEXT_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>]+")


def _safe_call(fn, *args, **kwargs):
    """Call ``fn``; on any exception, return ``None`` instead of raising.

    Used for the "a source raised" error shapes (arxiv/crossref's
    ``HTTPError``, pubmed's ``PubMedError``). A dict-shaped error return
    (semanticscholar's convention) is not an exception, so it passes through
    untouched -- callers check ``isinstance(result, list)`` before trusting
    it.
    """
    try:
        return fn(*args, **kwargs)
    except Exception:
        return None


def _as_list(value):
    return value if isinstance(value, list) else []


def _find_by_doi(results, doi):
    doi_norm = (doi or "").strip().lower()
    if not doi_norm:
        return None
    for item in _as_list(results):
        if (item.get("doi") or "").strip().lower() == doi_norm:
            return item
    return None


def _find_by_id(results, id_):
    for item in _as_list(results):
        if item.get("id") == id_:
            return item
    return None


# ---------------------------------------------------------------------------
# 1. search_papers
# ---------------------------------------------------------------------------


def search_papers(query, sources=None, year_from=None, year_to=None, limit=20):
    """Fan out ``query`` across ``sources`` (default: all 4), merge + dedupe.

    Returns ``{results: [...], per_source_totals: {...}}`` (see the
    authoritative 5-tool signature table). Any single source failing (via
    any of the three error shapes) contributes 0 and never crashes the call.
    """
    source_order = list(sources) if sources else list(DEFAULT_SOURCE_ORDER)

    results_by_source = {}
    for name in source_order:
        module = SOURCE_MODULES.get(name)
        if module is None:
            results_by_source[name] = []
            continue
        try:
            results_by_source[name] = module.search(
                query, year_from=year_from, year_to=year_to, limit=limit
            )
        except Exception as exc:
            # Captures arxiv/crossref's HTTPError and pubmed's PubMedError;
            # merge.py treats this non-list value as a 0-contribution error.
            results_by_source[name] = exc

    merged, per_source_totals = merge.dedupe_and_merge(results_by_source, source_order)

    cap = len(merged) if limit is None else max(0, int(limit))
    return {"results": merged[:cap], "per_source_totals": per_source_totals}


# ---------------------------------------------------------------------------
# 2. get_metadata
# ---------------------------------------------------------------------------


def _classify_id(id_):
    if _PMID_RE.match(id_):
        return "pubmed"
    if _DOI_RE.match(id_):
        return "doi"
    if _ARXIV_NEW_ID_RE.match(id_) or _ARXIV_OLD_ID_RE.match(id_):
        return "arxiv"
    return "unknown"


def _resolve_doi(doi):
    """DOI -> article, trying crossref first, then semanticscholar."""
    crossref_results = _safe_call(crossref.search, doi, limit=5)
    match = _find_by_doi(crossref_results, doi)
    if match:
        return match

    s2_results = _safe_call(semanticscholar.search, doi, limit=5)
    return _find_by_doi(s2_results, doi)


def _resolve_unknown(id_):
    """Fallback for an ID that doesn't look like a PMID/DOI/arXiv ID (e.g. a
    raw Semantic Scholar paper-ID hash) -- try each source's search with the
    ID as the query text, matching by exact ``id`` equality only."""
    for search_fn in (semanticscholar.search, crossref.search, arxiv.search):
        results = _safe_call(search_fn, id_, limit=5)
        match = _find_by_id(results, id_)
        if match:
            return match
    return None


def _resolve_one_id(id_):
    kind = _classify_id(id_)

    if kind == "pubmed":
        results = _safe_call(pubmed.fetch, [id_])
        items = _as_list(results)
        return items[0] if items else None

    if kind == "doi":
        return _resolve_doi(id_)

    if kind == "arxiv":
        results = _safe_call(arxiv.search, id_, limit=5)
        return _find_by_id(results, id_)

    return _resolve_unknown(id_)


def get_metadata(ids):
    """Batch-resolve mixed PMID/DOI/arXiv-ID (or other) ``ids`` to metadata.

    Dispatches each id by shape (see ``_classify_id``). An id that can't be
    resolved (source error, or genuinely not found) is silently skipped --
    it never fails the whole batch.
    """
    articles = []
    for id_ in ids:
        article = _resolve_one_id(id_)
        if article is not None:
            articles.append(article)
    return {"articles": articles}


# ---------------------------------------------------------------------------
# 3. verify_citation
# ---------------------------------------------------------------------------


def _extract_doi(text):
    match = _DOI_IN_TEXT_RE.search(text or "")
    if not match:
        return None
    return match.group(0).rstrip(".,;)]")


def _extract_title_guess(text):
    for quote in ('"', "'"):
        match = re.search(rf"{quote}([^{quote}]{{3,}}){quote}", text or "")
        if match:
            return match.group(1)
    return None


def _title_similarity(a, b):
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio()


def verify_citation(citation_text):
    """Verify whether ``citation_text`` corresponds to a real paper.

    Anti-hallucination heuristic: prefer an explicit DOI found in the text
    (exact CrossRef match => verified); otherwise extract a probable title
    (quoted substring, else the whole text) and search, verifying on a
    title-similarity threshold (>= 0.85, matching academic-search's own
    "Verified" tier).
    """
    doi = _extract_doi(citation_text)
    if doi:
        results = _as_list(_safe_call(crossref.search, doi, limit=5))
        match = _find_by_doi(results, doi)
        if match:
            return {
                "verified": True,
                "match": match,
                "candidates": [],
                "reason": f"DOI {doi} matched via CrossRef",
            }
        return {
            "verified": False,
            "match": None,
            "candidates": results,
            "reason": f"DOI {doi} found in citation text but not confirmed via CrossRef lookup",
        }

    title_guess = _extract_title_guess(citation_text) or citation_text
    results = _as_list(_safe_call(crossref.search, title_guess, limit=5))

    best = None
    best_score = 0.0
    for item in results:
        score = _title_similarity(title_guess, item.get("title") or "")
        if score > best_score:
            best_score = score
            best = item

    if best is not None and best_score >= TITLE_MATCH_THRESHOLD:
        return {
            "verified": True,
            "match": best,
            "candidates": [],
            "reason": f"title similarity {best_score:.2f} >= {TITLE_MATCH_THRESHOLD} threshold",
        }

    reason = (
        "no results found for citation text"
        if not results
        else f"best title similarity {best_score:.2f} below {TITLE_MATCH_THRESHOLD} threshold"
    )
    return {"verified": False, "match": None, "candidates": results, "reason": reason}


# ---------------------------------------------------------------------------
# 4. find_related
# ---------------------------------------------------------------------------


def find_related(id, limit=10):
    """Find related papers for ``id`` via Semantic Scholar's recommendations.

    Returns ``{seed, related}``. Neither an unresolvable seed nor an
    erroring/failing ``semanticscholar.related`` call is fatal -- ``seed``
    is ``None`` / ``related`` is ``[]`` respectively in those cases.
    """
    seed_articles = get_metadata([id])["articles"]
    seed = seed_articles[0] if seed_articles else None

    related_result = _safe_call(semanticscholar.related, id, limit=limit)
    related_list = _as_list(related_result)

    return {"seed": seed, "related": related_list}


# ---------------------------------------------------------------------------
# 5. export_citations
# ---------------------------------------------------------------------------


def export_citations(ids, format):
    """Export ``ids``' metadata as a citation file in ``format``.

    Returns ``{format, content, count}`` -- deliberately NO ``output_path``
    param (the citation-export skill writes ``content`` to disk itself).
    """
    articles = get_metadata(ids)["articles"]
    content = converters.render(articles, format)
    return {"format": format, "content": content, "count": len(articles)}


# ---------------------------------------------------------------------------
# MCP wiring (stdio transport) -- not exercised by unit tests above.
# ---------------------------------------------------------------------------


def build_server():
    """Build a fresh FastMCP app with the 5 tools registered.

    ``FastMCP.tool()`` registers the tool and returns the original function
    object unchanged, so this does not duplicate any tool logic -- it only
    wires the already-tested plain functions onto the MCP transport layer.
    """
    app = FastMCP(SERVER_NAME)
    for fn in (search_papers, get_metadata, verify_citation, find_related, export_citations):
        app.tool()(fn)
    return app


if __name__ == "__main__":
    build_server().run()
