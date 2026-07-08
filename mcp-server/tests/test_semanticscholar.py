import urllib.parse

import requests
import responses

from sources import semanticscholar

S2_SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"


def _related_url(paper_id):
    return (
        f"https://api.semanticscholar.org/recommendations/v1/papers/"
        f"forpaper/{paper_id}"
    )


@responses.activate
def test_search_request_has_query_and_fields():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"data": []},
        status=200,
    )
    semanticscholar.search("deep learning radiology", limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert "deep" in q["query"][0] and "radiology" in q["query"][0]
    assert "title" in q["fields"][0]
    assert "authors" in q["fields"][0]
    assert "abstract" in q["fields"][0]


@responses.activate
def test_no_year_filters_means_no_year_param():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"data": []},
        status=200,
    )
    semanticscholar.search("deep learning", limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert "year" not in q


@responses.activate
def test_year_from_and_to_becomes_range_param():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"data": []},
        status=200,
    )
    semanticscholar.search("deep learning", year_from=2020, year_to=2022, limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert q["year"][0] == "2020-2022"


@responses.activate
def test_year_from_only_becomes_open_ended_range():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"data": []},
        status=200,
    )
    semanticscholar.search("deep learning", year_from=2020, limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert q["year"][0] == "2020-"


@responses.activate
def test_year_to_only_becomes_open_started_range():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"data": []},
        status=200,
    )
    semanticscholar.search("deep learning", year_to=2022, limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert q["year"][0] == "-2022"


S2_SEARCH_FIXTURE = {
    "total": 2,
    "data": [
        {
            "paperId": "649def34f8be52c8b66281af98ae884c09aef38",
            "title": "Deep learning for radiology triage",
            "abstract": "We propose a deep learning triage system.",
            "venue": "Journal of Medical AI",
            "year": 2021,
            "authors": [
                {"authorId": "1", "name": "Jane Smith"},
                {"authorId": "2", "name": "John Doe"},
            ],
            "externalIds": {"DOI": "10.1000/example.doi", "ArXiv": "2101.00001"},
        },
        {
            "paperId": "abc123",
            "title": "A second paper",
            "abstract": None,
            "venue": None,
            "year": 2019,
            "authors": [],
            "externalIds": {},
        },
    ],
}


@responses.activate
def test_search_maps_data_to_schema():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json=S2_SEARCH_FIXTURE,
        status=200,
    )
    results = semanticscholar.search("deep learning radiology", limit=5)

    assert len(results) == 2

    first = results[0]
    assert first["id"] == "649def34f8be52c8b66281af98ae884c09aef38"
    assert first["source"] == "semanticscholar"
    assert first["title"] == "Deep learning for radiology triage"
    assert first["authors"] == ["Jane Smith", "John Doe"]
    assert first["year"] == 2021
    assert first["venue"] == "Journal of Medical AI"
    assert first["doi"] == "10.1000/example.doi"
    assert "triage system" in first["abstract"]

    second = results[1]
    assert second["id"] == "abc123"
    assert second["authors"] == []
    assert second["venue"] is None
    assert second["doi"] is None
    assert second["abstract"] is None


@responses.activate
def test_no_data_returns_empty_list():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"data": []},
        status=200,
    )
    assert semanticscholar.search("no such term exists xyz123", limit=5) == []


@responses.activate
def test_search_429_returns_structured_error_not_raises():
    """S2's public API rate-limits aggressively; a 429 must never crash the
    caller -- it must come back as a structured error dict."""
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        json={"message": "Too Many Requests"},
        status=429,
    )
    result = semanticscholar.search("deep learning", limit=5)

    assert isinstance(result, dict)
    assert result["error"] == "rate_limited"


@responses.activate
def test_search_network_error_returns_structured_error_not_raises():
    responses.add(
        responses.GET,
        S2_SEARCH_URL,
        body=requests.exceptions.ConnectionError("boom"),
    )
    result = semanticscholar.search("deep learning", limit=5)

    assert isinstance(result, dict)
    assert result["error"] == "request_failed"


@responses.activate
def test_related_hits_recommendations_endpoint_with_fields_and_limit():
    paper_id = "649def34f8be52c8b66281af98ae884c09aef38"
    responses.add(
        responses.GET,
        _related_url(paper_id),
        json={"recommendedPapers": []},
        status=200,
    )
    semanticscholar.related(paper_id, limit=7)

    sent = responses.calls[0].request.url
    parsed = urllib.parse.urlparse(sent)
    assert parsed.path == f"/recommendations/v1/papers/forpaper/{paper_id}"
    q = urllib.parse.parse_qs(parsed.query)
    assert "title" in q["fields"][0]
    assert q["limit"][0] == "7"


@responses.activate
def test_related_maps_recommended_papers_to_schema():
    paper_id = "649def34f8be52c8b66281af98ae884c09aef38"
    responses.add(
        responses.GET,
        _related_url(paper_id),
        json={
            "recommendedPapers": [
                {
                    "paperId": "rec1",
                    "title": "Related paper one",
                    "abstract": "An abstract.",
                    "venue": "Some Venue",
                    "year": 2020,
                    "authors": [{"authorId": "9", "name": "Alice Author"}],
                    "externalIds": {"DOI": "10.1000/rec.doi"},
                }
            ]
        },
        status=200,
    )
    results = semanticscholar.related(paper_id, limit=5)

    assert len(results) == 1
    first = results[0]
    assert first["id"] == "rec1"
    assert first["source"] == "semanticscholar"
    assert first["title"] == "Related paper one"
    assert first["authors"] == ["Alice Author"]
    assert first["doi"] == "10.1000/rec.doi"


@responses.activate
def test_related_429_returns_structured_error_not_raises():
    paper_id = "649def34f8be52c8b66281af98ae884c09aef38"
    responses.add(
        responses.GET,
        _related_url(paper_id),
        json={"message": "Too Many Requests"},
        status=429,
    )
    result = semanticscholar.related(paper_id, limit=5)

    assert isinstance(result, dict)
    assert result["error"] == "rate_limited"


@responses.activate
def test_related_network_error_returns_structured_error_not_raises():
    paper_id = "649def34f8be52c8b66281af98ae884c09aef38"
    responses.add(
        responses.GET,
        _related_url(paper_id),
        body=requests.exceptions.ConnectionError("boom"),
    )
    result = semanticscholar.related(paper_id, limit=5)

    assert isinstance(result, dict)
    assert result["error"] == "request_failed"
