import urllib.parse

import responses

from sources import crossref

CROSSREF_URL = "https://api.crossref.org/works"


@responses.activate
def test_request_has_query_and_polite_mailto():
    responses.add(
        responses.GET,
        CROSSREF_URL,
        json={"message": {"items": []}},
        status=200,
    )
    crossref.search("deep learning radiology", limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert "deep" in q["query"][0] and "radiology" in q["query"][0]
    assert q["mailto"][0] == "research-powers@users.noreply.github.com"


@responses.activate
def test_no_year_filters_means_no_filter_param():
    responses.add(
        responses.GET,
        CROSSREF_URL,
        json={"message": {"items": []}},
        status=200,
    )
    crossref.search("deep learning", limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert "filter" not in q


@responses.activate
def test_year_filters_add_from_and_until_pub_date():
    responses.add(
        responses.GET,
        CROSSREF_URL,
        json={"message": {"items": []}},
        status=200,
    )
    crossref.search("deep learning", year_from=2020, year_to=2022, limit=5)

    sent = responses.calls[0].request.url
    decoded = urllib.parse.unquote_plus(sent)
    assert "from-pub-date:2020-01-01" in decoded
    assert "until-pub-date:2022-12-31" in decoded


CROSSREF_FIXTURE = {
    "message": {
        "items": [
            {
                "DOI": "10.1000/example.doi",
                "title": ["Deep learning for radiology triage"],
                "author": [
                    {"given": "Jane", "family": "Smith"},
                    {"given": "John", "family": "Doe"},
                ],
                "issued": {"date-parts": [[2021, 5]]},
                "container-title": ["Journal of Medical AI"],
                "abstract": "We propose a deep learning triage system.",
            },
            {
                "DOI": "10.1000/example2.doi",
                "title": ["A second paper"],
                "author": [{"name": "Collaborative Group"}],
                "issued": {"date-parts": [[2019]]},
                "container-title": [],
            },
        ]
    }
}


@responses.activate
def test_search_maps_message_items_to_schema():
    responses.add(
        responses.GET,
        CROSSREF_URL,
        json=CROSSREF_FIXTURE,
        status=200,
    )
    results = crossref.search("deep learning radiology", limit=5)

    assert len(results) == 2

    first = results[0]
    assert first["id"] == "10.1000/example.doi"
    assert first["source"] == "crossref"
    assert first["title"] == "Deep learning for radiology triage"
    assert first["authors"] == ["Jane Smith", "John Doe"]
    assert first["year"] == 2021
    assert first["doi"] == "10.1000/example.doi"
    assert first["venue"] == "Journal of Medical AI"
    assert "triage system" in first["abstract"]

    second = results[1]
    assert second["authors"] == ["Collaborative Group"]
    assert second["year"] == 2019
    assert second["venue"] is None
    assert second["abstract"] is None


@responses.activate
def test_abstract_jats_tags_are_stripped():
    """CrossRef abstracts arrive as raw JATS XML fragments; the returned
    abstract should be plain-ish text, consistent with the other sources."""
    responses.add(
        responses.GET,
        CROSSREF_URL,
        json={
            "message": {
                "items": [
                    {
                        "DOI": "10.1000/jats.doi",
                        "title": ["JATS abstract paper"],
                        "abstract": (
                            "<jats:p>We propose a <jats:italic>deep "
                            "learning</jats:italic> triage system.</jats:p>"
                        ),
                    }
                ]
            }
        },
        status=200,
    )
    results = crossref.search("jats test", limit=5)

    assert len(results) == 1
    abstract = results[0]["abstract"]
    assert "<jats:" not in abstract
    assert "</jats:" not in abstract
    assert abstract == "We propose a deep learning triage system."


@responses.activate
def test_no_items_returns_empty_list():
    responses.add(
        responses.GET,
        CROSSREF_URL,
        json={"message": {"items": []}},
        status=200,
    )
    assert crossref.search("no such term exists xyz123", limit=5) == []
