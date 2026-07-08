import urllib.parse

import pytest
import responses

from sources import pubmed

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


@responses.activate
def test_esearch_request_has_db_and_term():
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body="<eSearchResult><Count>0</Count><IdList></IdList></eSearchResult>",
        status=200,
    )
    pubmed.search("stroke rehabilitation", limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert q["db"][0] == "pubmed"
    assert "stroke" in q["term"][0] and "rehabilitation" in q["term"][0]


@responses.activate
def test_no_year_filters_means_no_datetype_clause():
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body="<eSearchResult><Count>0</Count><IdList></IdList></eSearchResult>",
        status=200,
    )
    pubmed.search("stroke rehabilitation", limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert "datetype" not in q


@responses.activate
def test_year_filters_add_mindate_maxdate_pdat():
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body="<eSearchResult><Count>0</Count><IdList></IdList></eSearchResult>",
        status=200,
    )
    pubmed.search("stroke", year_from=2020, year_to=2022, limit=5)

    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    assert q["datetype"][0] == "pdat"
    assert q["mindate"][0] == "2020"
    assert q["maxdate"][0] == "2022"


@responses.activate
def test_count_zero_is_a_real_empty_result():
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body="<eSearchResult><Count>0</Count><IdList></IdList></eSearchResult>",
        status=200,
    )
    assert pubmed.search("no such term exists xyz123", limit=5) == []
    # a real zero-hit result must not trigger an efetch call
    assert len(responses.calls) == 1


@responses.activate
def test_esearch_error_element_is_surfaced_not_silently_empty():
    """spec §4.4: nature-skills silently returned [] on an <ERROR> element.

    An explicit ERROR element means the query itself failed (e.g. bad db
    name) -- this must never be conflated with a real zero-hit search.
    """
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body=(
            "<eSearchResult><ERROR>Invalid db name specified: pubmedx</ERROR>"
            "</eSearchResult>"
        ),
        status=200,
    )
    with pytest.raises(pubmed.PubMedError):
        pubmed.search("stroke rehabilitation", limit=5)
    # must not have proceeded to efetch after an ERROR element
    assert len(responses.calls) == 1


@responses.activate
def test_count_positive_but_no_ids_is_surfaced_as_error_not_empty_list():
    """spec §4.4: Count>0 with no resolvable PMIDs (missing IdList/WebEnv)
    is an anomaly, not a real-zero result -- must not silently become []."""
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body="<eSearchResult><Count>42</Count></eSearchResult>",
        status=200,
    )
    with pytest.raises(pubmed.PubMedError):
        pubmed.search("stroke rehabilitation", limit=5)


EFETCH_FIXTURE = """<?xml version="1.0"?>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>12345678</PMID>
      <Article>
        <ArticleTitle>A study of stroke rehabilitation outcomes</ArticleTitle>
        <Journal>
          <Title>Journal of Neurology</Title>
          <JournalIssue>
            <PubDate><Year>2021</Year></PubDate>
          </JournalIssue>
        </Journal>
        <Abstract>
          <AbstractText>Background: stroke rehabilitation matters.</AbstractText>
        </Abstract>
        <AuthorList>
          <Author>
            <LastName>Smith</LastName>
            <ForeName>Jane</ForeName>
          </Author>
        </AuthorList>
        <ELocationID EIdType="doi">10.1000/example.doi</ELocationID>
      </Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""


@responses.activate
def test_search_end_to_end_maps_to_schema():
    responses.add(
        responses.GET,
        ESEARCH_URL,
        body="<eSearchResult><Count>1</Count><IdList><Id>12345678</Id></IdList></eSearchResult>",
        status=200,
    )
    responses.add(
        responses.GET,
        EFETCH_URL,
        body=EFETCH_FIXTURE,
        status=200,
    )
    results = pubmed.search("stroke rehabilitation", limit=5)

    assert len(results) == 1
    r = results[0]
    assert r["id"] == "12345678"
    assert r["source"] == "pubmed"
    assert r["title"] == "A study of stroke rehabilitation outcomes"
    assert r["authors"] == ["Jane Smith"]
    assert r["year"] == 2021
    assert r["venue"] == "Journal of Neurology"
    assert r["doi"] == "10.1000/example.doi"
    assert "stroke rehabilitation matters" in r["abstract"]

    # efetch call should target the resolved PMID
    efetch_sent = responses.calls[1].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(efetch_sent).query)
    assert q["id"][0] == "12345678"
    assert q["db"][0] == "pubmed"


@responses.activate
def test_fetch_direct_by_pmids():
    responses.add(
        responses.GET,
        EFETCH_URL,
        body=EFETCH_FIXTURE,
        status=200,
    )
    results = pubmed.fetch(["12345678"])
    assert len(results) == 1
    assert results[0]["id"] == "12345678"


def test_fetch_empty_pmids_returns_empty_without_request():
    assert pubmed.fetch([]) == []
