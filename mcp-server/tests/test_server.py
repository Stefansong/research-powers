"""Tests for server.py's 5 orchestrated tools.

Per Task 24 brief: every tool function must be directly importable and
callable *without* going through the MCP stdio transport (so a NameError/
typo inside a tool body can never hide behind an untested transport layer --
this is the "nature-skills NameError" lesson). Sources are mocked at the
function level (``monkeypatch.setattr(server.<module>, "<fn>", ...)``); no
real network calls are made.
"""

import requests

import server
from sources.pubmed import PubMedError


def _paper(id_, source, title, year, doi=None, abstract=None, authors=None, venue="V"):
    return {
        "id": id_,
        "source": source,
        "title": title,
        "authors": authors or ["A. Author"],
        "year": year,
        "venue": venue,
        "doi": doi,
        "abstract": abstract,
    }


# ---------------------------------------------------------------------------
# search_papers
# ---------------------------------------------------------------------------


def test_search_papers_returns_results_and_per_source_totals(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "search",
        lambda query, year_from=None, year_to=None, limit=20: [
            _paper("1", "pubmed", "Paper A", 2021, doi="10.1/a")
        ],
    )
    monkeypatch.setattr(
        server.arxiv, "search",
        lambda query, year_from=None, year_to=None, limit=20: [
            _paper("2101.0001", "arxiv", "Paper B", 2020)
        ],
    )
    monkeypatch.setattr(
        server.crossref, "search",
        lambda query, year_from=None, year_to=None, limit=20: [],
    )
    monkeypatch.setattr(
        server.semanticscholar, "search",
        lambda query, year_from=None, year_to=None, limit=20: [],
    )

    result = server.search_papers("deep learning", sources=["pubmed", "arxiv", "crossref", "semanticscholar"])

    assert set(result.keys()) == {"results", "per_source_totals"}
    assert result["per_source_totals"] == {
        "pubmed": 1, "arxiv": 1, "crossref": 0, "semanticscholar": 0,
    }
    ids = {r["id"] for r in result["results"]}
    assert ids == {"1", "2101.0001"}
    for r in result["results"]:
        assert set(r.keys()) == {"id", "source", "title", "authors", "year", "venue", "doi", "abstract"}


def test_search_papers_tolerates_one_source_raising_httperror(monkeypatch):
    def boom(*a, **kw):
        raise requests.HTTPError("500")

    monkeypatch.setattr(server.arxiv, "search", boom)
    monkeypatch.setattr(server.crossref, "search", lambda *a, **kw: [])
    monkeypatch.setattr(
        server.pubmed, "search",
        lambda *a, **kw: [_paper("1", "pubmed", "Real Result", 2022, doi="10.1/real")],
    )
    monkeypatch.setattr(server.semanticscholar, "search", lambda *a, **kw: [])

    result = server.search_papers("x", sources=["arxiv", "crossref", "pubmed", "semanticscholar"])

    assert result["per_source_totals"]["arxiv"] == 0
    assert len(result["results"]) == 1
    assert result["results"][0]["id"] == "1"


def test_search_papers_tolerates_pubmed_error_raised(monkeypatch):
    def boom(*a, **kw):
        raise PubMedError("esearch error")

    monkeypatch.setattr(server.pubmed, "search", boom)
    monkeypatch.setattr(server.arxiv, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.crossref, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.semanticscholar, "search", lambda *a, **kw: [])

    result = server.search_papers("x", sources=["pubmed", "arxiv", "crossref", "semanticscholar"])

    assert result["per_source_totals"]["pubmed"] == 0
    assert result["results"] == []


def test_search_papers_tolerates_semanticscholar_dict_error_shape(monkeypatch):
    monkeypatch.setattr(
        server.semanticscholar, "search",
        lambda *a, **kw: {"error": "rate_limited", "detail": "429"},
    )
    monkeypatch.setattr(server.pubmed, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.arxiv, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.crossref, "search", lambda *a, **kw: [])

    result = server.search_papers("x", sources=["pubmed", "arxiv", "crossref", "semanticscholar"])

    assert result["per_source_totals"]["semanticscholar"] == 0
    assert result["results"] == []


def test_search_papers_all_three_error_shapes_at_once_still_returns_the_real_results(monkeypatch):
    """Direct coverage of the brief's required scenario: one source raises
    HTTPError, one raises PubMedError, one returns a {"error"} dict, and one
    returns real results -- search_papers must return the real results with
    correct per_source_totals, not crash."""

    def raise_http(*a, **kw):
        raise requests.HTTPError("500")

    def raise_pubmed(*a, **kw):
        raise PubMedError("boom")

    monkeypatch.setattr(server.arxiv, "search", raise_http)
    monkeypatch.setattr(server.pubmed, "search", raise_pubmed)
    monkeypatch.setattr(
        server.semanticscholar, "search",
        lambda *a, **kw: {"error": "rate_limited", "detail": "429"},
    )
    monkeypatch.setattr(
        server.crossref, "search",
        lambda *a, **kw: [_paper("10.1/real", "crossref", "Only Real Result", 2023, doi="10.1/real")],
    )

    result = server.search_papers(
        "anything", sources=["arxiv", "pubmed", "semanticscholar", "crossref"]
    )

    assert result["per_source_totals"] == {
        "arxiv": 0, "pubmed": 0, "semanticscholar": 0, "crossref": 1,
    }
    assert len(result["results"]) == 1
    assert result["results"][0]["doi"] == "10.1/real"


def test_search_papers_default_sources_is_all_four(monkeypatch):
    calls = []
    for name in ("pubmed", "arxiv", "crossref", "semanticscholar"):
        module = getattr(server, name)
        monkeypatch.setattr(
            module, "search",
            (lambda n: (lambda *a, **kw: (calls.append(n), [])[1]))(name),
        )

    server.search_papers("x")
    assert set(calls) == {"pubmed", "arxiv", "crossref", "semanticscholar"}


def test_search_papers_respects_limit(monkeypatch):
    many = [_paper(str(i), "pubmed", f"Paper {i}", 2020, doi=f"10.1/{i}") for i in range(10)]
    monkeypatch.setattr(server.pubmed, "search", lambda *a, **kw: many)
    monkeypatch.setattr(server.arxiv, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.crossref, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.semanticscholar, "search", lambda *a, **kw: [])

    result = server.search_papers("x", sources=["pubmed", "arxiv", "crossref", "semanticscholar"], limit=3)
    assert len(result["results"]) == 3


def test_search_papers_limit_zero_returns_zero_results_not_unlimited(monkeypatch):
    """Task-24-review Fix 1: limit=0 is a valid, meaningful request for zero
    results -- it must not be treated as falsy-therefore-unlimited."""
    monkeypatch.setattr(
        server.pubmed, "search",
        lambda *a, **kw: [_paper("1", "pubmed", "Paper A", 2021, doi="10.1/a")],
    )
    monkeypatch.setattr(server.arxiv, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.crossref, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.semanticscholar, "search", lambda *a, **kw: [])

    result = server.search_papers("x", sources=["pubmed", "arxiv", "crossref", "semanticscholar"], limit=0)
    assert result["results"] == []


def test_search_papers_default_limit_still_caps_at_twenty(monkeypatch):
    many = [_paper(str(i), "pubmed", f"Paper {i}", 2020, doi=f"10.1/{i}") for i in range(30)]
    monkeypatch.setattr(server.pubmed, "search", lambda *a, **kw: many)
    monkeypatch.setattr(server.arxiv, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.crossref, "search", lambda *a, **kw: [])
    monkeypatch.setattr(server.semanticscholar, "search", lambda *a, **kw: [])

    result = server.search_papers("x", sources=["pubmed", "arxiv", "crossref", "semanticscholar"])
    assert len(result["results"]) == 20


# ---------------------------------------------------------------------------
# get_metadata
# ---------------------------------------------------------------------------


def test_get_metadata_dispatches_pmid_to_pubmed_fetch(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "PubMed Paper", 2020)],
    )
    result = server.get_metadata(["123456"])
    assert set(result.keys()) == {"articles"}
    assert len(result["articles"]) == 1
    assert result["articles"][0]["id"] == "123456"
    assert result["articles"][0]["source"] == "pubmed"


def test_get_metadata_dispatches_doi_to_crossref(monkeypatch):
    monkeypatch.setattr(
        server.crossref, "search",
        lambda query, **kw: [_paper("10.1000/xyz", "crossref", "Crossref Paper", 2019, doi="10.1000/xyz")],
    )
    result = server.get_metadata(["10.1000/xyz"])
    assert len(result["articles"]) == 1
    assert result["articles"][0]["doi"] == "10.1000/xyz"
    assert result["articles"][0]["source"] == "crossref"


def test_get_metadata_dispatches_arxiv_id_to_arxiv(monkeypatch):
    monkeypatch.setattr(
        server.arxiv, "search",
        lambda query, **kw: [_paper("1706.03762", "arxiv", "Attention", 2017)],
    )
    result = server.get_metadata(["1706.03762"])
    assert len(result["articles"]) == 1
    assert result["articles"][0]["id"] == "1706.03762"
    assert result["articles"][0]["source"] == "arxiv"


def test_get_metadata_mixed_batch_all_ids_resolved(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "PubMed Paper", 2020)],
    )
    monkeypatch.setattr(
        server.crossref, "search",
        lambda query, **kw: [_paper("10.1/x", "crossref", "Crossref Paper", 2019, doi="10.1/x")],
    )
    monkeypatch.setattr(
        server.arxiv, "search",
        lambda query, **kw: [_paper("1706.03762", "arxiv", "Attention", 2017)],
    )

    result = server.get_metadata(["123456", "10.1/x", "1706.03762"])
    ids = {a["id"] for a in result["articles"]}
    assert ids == {"123456", "10.1/x", "1706.03762"}


def test_get_metadata_unresolvable_id_is_skipped_not_fatal(monkeypatch):
    monkeypatch.setattr(server.pubmed, "fetch", lambda pmids: [])
    result = server.get_metadata(["999999999"])
    assert result["articles"] == []


def test_get_metadata_source_exception_does_not_crash_whole_batch(monkeypatch):
    def boom(pmids):
        raise PubMedError("efetch failed")

    monkeypatch.setattr(server.pubmed, "fetch", boom)
    monkeypatch.setattr(
        server.arxiv, "search",
        lambda query, **kw: [_paper("1706.03762", "arxiv", "Attention", 2017)],
    )

    result = server.get_metadata(["123456", "1706.03762"])
    ids = {a["id"] for a in result["articles"]}
    assert ids == {"1706.03762"}


# ---------------------------------------------------------------------------
# verify_citation
# ---------------------------------------------------------------------------


def test_verify_citation_doi_in_text_matches_crossref(monkeypatch):
    monkeypatch.setattr(
        server.crossref, "search",
        lambda query, **kw: [_paper("10.1038/s41586-020-1234-5", "crossref", "Some Real Paper", 2020, doi="10.1038/s41586-020-1234-5")],
    )
    citation = "Smith J. Some Real Paper. Nature. 2020. doi:10.1038/s41586-020-1234-5"
    result = server.verify_citation(citation)

    assert set(result.keys()) == {"verified", "match", "candidates", "reason"}
    assert result["verified"] is True
    assert result["match"]["doi"] == "10.1038/s41586-020-1234-5"


def test_verify_citation_doi_in_text_not_found_is_unverified(monkeypatch):
    monkeypatch.setattr(server.crossref, "search", lambda query, **kw: [])
    citation = "Fake Author. Fake Paper. doi:10.9999/doesnotexist"
    result = server.verify_citation(citation)

    assert result["verified"] is False
    assert result["match"] is None
    assert "reason" in result


def test_verify_citation_title_only_high_similarity_is_verified(monkeypatch):
    monkeypatch.setattr(
        server.crossref, "search",
        lambda query, **kw: [_paper("10.1/y", "crossref", "Deep Learning for Radiology Triage", 2021, doi="10.1/y")],
    )
    citation = '"Deep Learning for Radiology Triage" Smith et al. 2021'
    result = server.verify_citation(citation)

    assert result["verified"] is True
    assert result["match"] is not None


def test_verify_citation_no_match_returns_candidates_and_reason(monkeypatch):
    monkeypatch.setattr(
        server.crossref, "search",
        lambda query, **kw: [_paper("10.1/z", "crossref", "Completely Unrelated Title About Frogs", 2015, doi="10.1/z")],
    )
    citation = '"A Totally Different Paper on Quantum Computing" Doe 2022'
    result = server.verify_citation(citation)

    assert result["verified"] is False
    assert isinstance(result["candidates"], list)
    assert result["reason"]


def test_verify_citation_source_error_does_not_crash(monkeypatch):
    def boom(*a, **kw):
        raise requests.HTTPError("500")

    monkeypatch.setattr(server.crossref, "search", boom)
    result = server.verify_citation("Some citation text with no doi")

    assert result["verified"] is False
    assert result["candidates"] == []


# ---------------------------------------------------------------------------
# find_related
# ---------------------------------------------------------------------------


def test_find_related_returns_seed_and_related(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "Seed Paper", 2020)],
    )
    monkeypatch.setattr(
        server.semanticscholar, "related",
        lambda paper_id, limit=10: [_paper("rel1", "semanticscholar", "Related Paper", 2019)],
    )

    result = server.find_related("123456", limit=5)

    assert set(result.keys()) == {"seed", "related"}
    assert result["seed"]["id"] == "123456"
    assert len(result["related"]) == 1
    assert result["related"][0]["id"] == "rel1"


def test_find_related_tolerates_s2_error_dict_shape(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "Seed Paper", 2020)],
    )
    monkeypatch.setattr(
        server.semanticscholar, "related",
        lambda paper_id, limit=10: {"error": "rate_limited", "detail": "429"},
    )

    result = server.find_related("123456", limit=5)
    assert result["related"] == []
    assert result["seed"]["id"] == "123456"


def test_find_related_tolerates_s2_raising(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "Seed Paper", 2020)],
    )

    def boom(paper_id, limit=10):
        raise requests.exceptions.RequestException("network down")

    monkeypatch.setattr(server.semanticscholar, "related", boom)

    result = server.find_related("123456", limit=5)
    assert result["related"] == []


def test_find_related_unresolvable_seed_returns_none_seed_not_fatal(monkeypatch):
    monkeypatch.setattr(server.pubmed, "fetch", lambda pmids: [])
    monkeypatch.setattr(server.crossref, "search", lambda query, **kw: [])
    monkeypatch.setattr(server.arxiv, "search", lambda query, **kw: [])
    monkeypatch.setattr(server.semanticscholar, "search", lambda query, **kw: [])
    monkeypatch.setattr(
        server.semanticscholar, "related",
        lambda paper_id, limit=10: [_paper("rel1", "semanticscholar", "Related Paper", 2019)],
    )

    result = server.find_related("999999999", limit=5)
    assert result["seed"] is None
    assert len(result["related"]) == 1


# ---------------------------------------------------------------------------
# export_citations
# ---------------------------------------------------------------------------


def test_export_citations_ris(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "Exported Paper", 2020, doi="10.1/exp")],
    )
    result = server.export_citations(["123456"], "ris")

    assert set(result.keys()) == {"format", "content", "count"}
    assert result["format"] == "ris"
    assert result["count"] == 1
    assert "TY  - JOUR" in result["content"]


def test_export_citations_bibtex(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "Exported Paper", 2020, doi="10.1/exp")],
    )
    result = server.export_citations(["123456"], "bibtex")

    assert result["format"] == "bibtex"
    assert "@article{" in result["content"]


def test_export_citations_enw(monkeypatch):
    monkeypatch.setattr(
        server.pubmed, "fetch",
        lambda pmids: [_paper(pmids[0], "pubmed", "Exported Paper", 2020, doi="10.1/exp")],
    )
    result = server.export_citations(["123456"], "enw")

    assert result["format"] == "enw"
    assert "%0" in result["content"]


def test_export_citations_no_output_path_param_in_signature():
    """export_citations must NOT accept output_path -- Task 15's
    citation-export skill writes content to disk itself."""
    import inspect

    sig = inspect.signature(server.export_citations)
    assert "output_path" not in sig.parameters
    assert list(sig.parameters)[:2] == ["ids", "format"]


# ---------------------------------------------------------------------------
# server module / MCP wiring smoke checks
# ---------------------------------------------------------------------------


def test_server_module_exposes_all_five_tool_functions_directly_callable():
    """Every tool must be a plain top-level function importable and callable
    without the MCP transport -- guards against a NameError/typo hiding
    behind an unexercised transport layer."""
    for name in ("search_papers", "get_metadata", "verify_citation", "find_related", "export_citations"):
        assert hasattr(server, name), f"server.{name} missing"
        assert callable(getattr(server, name))


def test_build_server_registers_mcp_app_with_five_tools():
    mcp_app = server.build_server()
    # FastMCP keeps its registered tools in a tool manager; just assert the
    # five tool names round-trip through it without touching the transport.
    tools = mcp_app._tool_manager.list_tools()
    names = {t.name for t in tools}
    assert names == {
        "search_papers", "get_metadata", "verify_citation", "find_related", "export_citations",
    }
