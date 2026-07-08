import responses
import urllib.parse

from sources import arxiv


@responses.activate
def test_multiword_query_not_double_encoded():
    responses.add(
        responses.GET,
        "http://export.arxiv.org/api/query",
        body='<feed xmlns="http://www.w3.org/2005/Atom"></feed>',
        status=200,
    )
    arxiv.search("deep learning", limit=5)
    sent = responses.calls[0].request.url
    q = urllib.parse.parse_qs(urllib.parse.urlparse(sent).query)
    # search_query 应含空格编码为 + 或 %20，绝不能出现 %2B(字面加号) 连接词
    assert "%2B" not in sent, f"double-encoded plus in {sent}"
    assert "deep" in q["search_query"][0] and "learning" in q["search_query"][0]


@responses.activate
def test_no_year_filters_means_no_submitted_date_clause():
    responses.add(
        responses.GET,
        "http://export.arxiv.org/api/query",
        body='<feed xmlns="http://www.w3.org/2005/Atom"></feed>',
        status=200,
    )
    arxiv.search("deep learning", limit=5)
    sent = responses.calls[0].request.url
    decoded = urllib.parse.unquote_plus(sent)
    assert "submittedDate" not in decoded, (
        f"submittedDate clause present without year filters: {decoded}"
    )


@responses.activate
def test_year_from_and_year_to_add_submitted_date_range():
    responses.add(
        responses.GET,
        "http://export.arxiv.org/api/query",
        body='<feed xmlns="http://www.w3.org/2005/Atom"></feed>',
        status=200,
    )
    arxiv.search("deep learning", year_from=2020, year_to=2022, limit=5)
    sent = responses.calls[0].request.url
    decoded = urllib.parse.unquote_plus(sent)
    assert "submittedDate:[20200101" in decoded, decoded
    assert "TO 20221231" in decoded, decoded
    # anti-double-encoding regression: no literal "%2B" in the raw (still-encoded) URL
    assert "%2B" not in sent, f"double-encoded plus in {sent}"


ATOM_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/1706.03762v5</id>
    <published>2017-06-12T17:57:34Z</published>
    <title>Attention Is All You Need</title>
    <summary>
      The dominant sequence transduction models are based on complex
      recurrent or convolutional neural networks.
    </summary>
    <author>
      <name>Ashish Vaswani</name>
    </author>
    <author>
      <name>Noam Shazeer</name>
    </author>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/1810.04805v2</id>
    <published>2018-10-11T00:50:01Z</published>
    <title>
      BERT: Pre-training of Deep Bidirectional Transformers
      for Language Understanding
    </title>
    <summary>We introduce a new language representation model called BERT.</summary>
    <author>
      <name>Jacob Devlin</name>
    </author>
  </entry>
</feed>
"""


@responses.activate
def test_parses_atom_entries_into_schema():
    responses.add(
        responses.GET,
        "http://export.arxiv.org/api/query",
        body=ATOM_FIXTURE,
        status=200,
    )
    results = arxiv.search("transformers", limit=2)

    assert len(results) == 2

    first = results[0]
    assert first["id"] == "1706.03762v5"
    assert first["source"] == "arxiv"
    assert first["title"] == "Attention Is All You Need"
    assert first["authors"] == ["Ashish Vaswani", "Noam Shazeer"]
    assert first["year"] == 2017
    assert first["doi"] is None
    assert "sequence transduction" in first["abstract"]

    second = results[1]
    assert second["id"] == "1810.04805v2"
    assert second["title"] == (
        "BERT: Pre-training of Deep Bidirectional Transformers "
        "for Language Understanding"
    )
    assert second["authors"] == ["Jacob Devlin"]
    assert second["year"] == 2018
