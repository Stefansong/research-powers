"""Tests for sources/merge.py: dedup + merge + source-priority ordering.

merge.dedupe_and_merge(results_by_source, source_order) must tolerate the
three error shapes a source call can produce (see Task 24 brief / sources
module docstrings):
  1. arxiv.py / crossref.py: raise a ``requests.HTTPError`` -- caller (server.py)
     catches it and would store the raised exception *instance* in
     ``results_by_source`` (merge.py must not crash on that).
  2. pubmed.py: raises a typed ``PubMedError`` -- same handling as (1).
  3. semanticscholar.py: *returns* ``{"error": ...}`` (a dict, not a list) --
     merge.py must recognize this is not a results list.

In all three cases the source contributes 0 to per_source_totals and the
merge as a whole must still succeed with whatever other sources returned.
"""

import requests

from sources import merge


def _paper(id_, source, title, year, doi=None, abstract=None):
    return {
        "id": id_,
        "source": source,
        "title": title,
        "authors": ["A. Author"],
        "year": year,
        "venue": "Some Venue",
        "doi": doi,
        "abstract": abstract,
    }


def test_dedupe_by_doi_prefers_earlier_source_for_scalar_fields_but_labels_both_sources():
    """Task-24-review Fix 2: a multi-source hit must be labeled with ALL
    hitting sources (joined by "+", ordered by source_order), and scalar
    fields must backfill from lower-priority sources when the higher-priority
    source's value is missing/empty -- not winner-take-all."""
    results_by_source = {
        "pubmed": [_paper("1", "pubmed", "Deep Learning for X", 2021, doi="10.1/ABC", abstract=None)],
        "crossref": [_paper("10.1/abc", "crossref", "Deep Learning for X", 2021, doi="10.1/abc", abstract="crossref abstract")],
    }
    # give crossref's copy a venue the pubmed copy lacks
    results_by_source["pubmed"][0]["venue"] = ""
    results_by_source["crossref"][0]["venue"] = "Crossref Venue"

    merged, totals = merge.dedupe_and_merge(results_by_source, ["pubmed", "crossref"])

    assert len(merged) == 1
    # combined label, ordered by source_order (pubmed first)
    assert merged[0]["source"] == "pubmed+crossref"
    # pubmed (higher priority) had no abstract/venue -> backfilled from crossref
    assert merged[0]["abstract"] == "crossref abstract"
    assert merged[0]["venue"] == "Crossref Venue"
    # title/year came from pubmed (present in both, pubmed wins as higher priority)
    assert merged[0]["title"] == "Deep Learning for X"
    assert merged[0]["year"] == 2021
    assert totals == {"pubmed": 1, "crossref": 1}


def test_dedupe_by_doi_case_insensitive():
    results_by_source = {
        "arxiv": [_paper("a1", "arxiv", "Some Paper", 2020, doi="10.5/XYZ")],
        "crossref": [_paper("10.5/xyz", "crossref", "Some Paper", 2020, doi="10.5/xyz")],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["arxiv", "crossref"])

    assert len(merged) == 1
    assert merged[0]["source"] == "arxiv+crossref"
    assert totals == {"arxiv": 1, "crossref": 1}


def test_dedupe_by_normalized_title_and_year_when_no_doi():
    results_by_source = {
        "arxiv": [_paper("1706.03762", "arxiv", "Attention Is All You Need", 2017, doi=None)],
        "semanticscholar": [_paper("s2id1", "semanticscholar", "Attention is all you need!", 2017, doi=None)],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["arxiv", "semanticscholar"])

    assert len(merged) == 1
    # non-DOI dedup collision across two sources -> combined label too
    assert merged[0]["source"] == "arxiv+semanticscholar"
    assert totals == {"arxiv": 1, "semanticscholar": 1}


def test_dedupe_by_normalized_title_and_year_backfills_missing_fields():
    """Same collision as above but with the higher-priority (arxiv) record
    missing its venue/abstract -- must be backfilled from semanticscholar."""
    arxiv_paper = _paper("1706.03762", "arxiv", "Attention Is All You Need", 2017, doi=None)
    arxiv_paper["venue"] = ""
    s2_paper = _paper("s2id1", "semanticscholar", "Attention is all you need!", 2017, doi=None, abstract="s2 abstract")
    s2_paper["venue"] = "NeurIPS"
    results_by_source = {
        "arxiv": [arxiv_paper],
        "semanticscholar": [s2_paper],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["arxiv", "semanticscholar"])

    assert len(merged) == 1
    assert merged[0]["source"] == "arxiv+semanticscholar"
    assert merged[0]["venue"] == "NeurIPS"
    assert merged[0]["abstract"] == "s2 abstract"
    # title stays arxiv's own (higher priority, non-empty)
    assert merged[0]["title"] == "Attention Is All You Need"
    assert totals == {"arxiv": 1, "semanticscholar": 1}


def test_single_source_hit_source_label_unchanged():
    results_by_source = {
        "arxiv": [_paper("1", "arxiv", "Solo Paper", 2020)],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["arxiv", "crossref"])

    assert len(merged) == 1
    assert merged[0]["source"] == "arxiv"
    assert totals == {"arxiv": 1, "crossref": 0}


def test_no_dedupe_when_titles_differ():
    results_by_source = {
        "arxiv": [_paper("1", "arxiv", "Paper One", 2020)],
        "crossref": [_paper("2", "crossref", "Paper Two", 2020)],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["arxiv", "crossref"])

    assert len(merged) == 2
    assert totals == {"arxiv": 1, "crossref": 1}


def test_per_source_totals_counts_raw_returned_before_dedup():
    results_by_source = {
        "pubmed": [
            _paper("1", "pubmed", "Paper A", 2020, doi="10.1/a"),
            _paper("2", "pubmed", "Paper B", 2021, doi="10.1/b"),
        ],
        "crossref": [_paper("10.1/a", "crossref", "Paper A", 2020, doi="10.1/a")],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["pubmed", "crossref"])

    # pubmed contributed 2 raw results, crossref contributed 1 raw result,
    # even though the merged (deduped) list only has 2 total entries.
    assert totals == {"pubmed": 2, "crossref": 1}
    assert len(merged) == 2


def test_priority_order_is_driven_by_source_order_param_not_dict_iteration():
    results_by_source = {
        "crossref": [_paper("10.1/z", "crossref", "Priority Test", 2019, doi="10.1/z", abstract="crossref wins")],
        "pubmed": [_paper("99", "pubmed", "Priority Test", 2019, doi="10.1/z", abstract="pubmed wins")],
    }
    # source_order says pubmed should win, even though "crossref" appears
    # first in the dict literal above (dict iteration order != priority).
    merged, totals = merge.dedupe_and_merge(results_by_source, ["pubmed", "crossref"])

    assert len(merged) == 1
    assert merged[0]["abstract"] == "pubmed wins"


def test_dict_error_shape_from_semanticscholar_contributes_zero_and_does_not_crash():
    results_by_source = {
        "pubmed": [_paper("1", "pubmed", "Real Result", 2022, doi="10.1/real")],
        "semanticscholar": {"error": "rate_limited", "detail": "429"},
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["pubmed", "semanticscholar"])

    assert len(merged) == 1
    assert merged[0]["source"] == "pubmed"
    assert totals == {"pubmed": 1, "semanticscholar": 0}


def test_exception_instance_shape_from_arxiv_or_pubmed_contributes_zero_and_does_not_crash():
    results_by_source = {
        "arxiv": requests.HTTPError("500 server error"),
        "pubmed": [_paper("1", "pubmed", "Real Result", 2022, doi="10.1/real")],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["arxiv", "pubmed"])

    assert len(merged) == 1
    assert merged[0]["source"] == "pubmed"
    assert totals == {"arxiv": 0, "pubmed": 1}


def test_all_sources_error_returns_empty_merge_not_a_crash():
    results_by_source = {
        "arxiv": requests.HTTPError("boom"),
        "crossref": requests.HTTPError("boom"),
        "pubmed": Exception("PubMedError: boom"),
        "semanticscholar": {"error": "request_failed", "detail": "boom"},
    }
    merged, totals = merge.dedupe_and_merge(
        results_by_source, ["arxiv", "crossref", "pubmed", "semanticscholar"]
    )

    assert merged == []
    assert totals == {"arxiv": 0, "crossref": 0, "pubmed": 0, "semanticscholar": 0}


def test_source_missing_from_results_by_source_defaults_to_zero():
    results_by_source = {
        "pubmed": [_paper("1", "pubmed", "Real Result", 2022, doi="10.1/real")],
    }
    merged, totals = merge.dedupe_and_merge(results_by_source, ["pubmed", "arxiv"])

    assert len(merged) == 1
    assert totals == {"pubmed": 1, "arxiv": 0}


def test_empty_input_returns_empty_merge_and_zero_totals():
    merged, totals = merge.dedupe_and_merge({}, ["pubmed", "arxiv"])

    assert merged == []
    assert totals == {"pubmed": 0, "arxiv": 0}
