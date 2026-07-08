"""PubMed source: two-step NCBI E-utilities flow (esearch -> efetch).

PubMed has no single "search and get full records" endpoint. ``esearch``
resolves a free-text ``term`` into a list of PMIDs (plus a ``Count`` and,
optionally, ``WebEnv``/``QueryKey`` history-server credentials); ``efetch``
then takes explicit PMIDs and returns the full article XML. We deliberately
fetch by explicit ``id=<comma-joined PMIDs>`` rather than by WebEnv/QueryKey
history: relying on the history server means a response with ``Count>0`` but
no ``WebEnv`` (which NCBI does sometimes return, e.g. when history isn't
established) silently produces zero fetchable records. Passing PMIDs
directly sidesteps that failure mode entirely, and it doubles as the
implementation of the standalone ``fetch(pmids)`` entry point.

As with arxiv.py, ``query``/``term`` is handed to ``requests`` untouched via
``params=`` for single-pass percent-encoding -- never pre-urlencode here.

NCBI E-utilities without an API key are rate-limited to 3 requests/second;
callers issuing back-to-back search()/fetch() calls should throttle.

Error handling (spec §4.4): esearch can report success (HTTP 200) while the
payload itself signals a problem, and nature-skills' failure mode was to let
that collapse into a silent empty list, indistinguishable from a genuine
zero-hit search. We distinguish two kinds of error signal:
  - an explicit ``<ERROR>`` element (e.g. malformed query, bad db name) is
    always fatal -- it means the request itself failed, regardless of what
    Count/IdList say;
  - an ``<ErrorList>`` (``PhraseNotFound``, ``FieldNotFound``, etc.) is only
    *advisory*. NCBI routinely attaches one alongside a valid non-zero
    Count/IdList -- e.g. an OR/field-tag query where one sub-term doesn't
    resolve but others do. It is only surfaced as a real error when it
    co-occurs with no usable PMIDs; when Count>0 and IdList has PMIDs, the
    ErrorList is ignored and the real results are returned.
  - separately, ``Count`` > 0 but no PMIDs were resolvable from ``<IdList>``
    (an anomalous response, not a real zero-hit result) is always fatal.
A genuine ``Count == 0`` with an empty (or absent) ``<IdList>`` is a real,
valid empty result and returns ``[]``.
"""

import xml.etree.ElementTree as ET

import requests

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
MAX_LIMIT = 100


class PubMedError(Exception):
    """Raised when PubMed's E-utilities report an error or an anomaly.

    Covers explicit ``<ERROR>`` payloads (always fatal), an ``<ErrorList>``
    that co-occurs with no usable PMIDs, and the "Count>0 but no PMIDs"
    anomaly -- see module docstring.
    """


def _text(el, tag):
    node = el.find(tag)
    return node.text.strip() if node is not None and node.text else None


def _find_fatal_error_text(root):
    """Return text for an explicit ``<ERROR>`` element, or ``None``.

    This is always fatal, regardless of Count/IdList -- it signals the
    request itself failed (e.g. bad db name), not a query-term issue.
    """
    error_el = root.find("ERROR")
    if error_el is not None and error_el.text:
        return error_el.text.strip()
    return None


def _find_advisory_error_text(root):
    """Return text for an ``<ErrorList>`` element, or ``None``.

    This is advisory only (e.g. ``PhraseNotFound``/``FieldNotFound`` for one
    sub-term of an OR/field-tag query) -- callers should ignore it whenever
    usable PMIDs were still resolved, and only surface it when there are
    none.
    """
    error_list = root.find("ErrorList")
    if error_list is not None and len(error_list) > 0:
        parts = [
            f"{child.tag}: {child.text.strip()}"
            for child in error_list
            if child.text
        ]
        if parts:
            return "; ".join(parts)

    return None


def search(query, year_from=None, year_to=None, limit=20):
    """Search PubMed for ``query``, returning a list of normalized dicts.

    year_from/year_to, when provided, are translated into esearch's
    ``mindate``/``maxdate`` params with ``datetype=pdat`` (publication date).
    Internally this resolves ``query`` to PMIDs via esearch, then delegates
    to ``fetch()`` for the full records.
    """
    limit = max(1, min(int(limit), MAX_LIMIT))

    params = {
        "db": "pubmed",
        "term": query,
        "retmax": limit,
        "retmode": "xml",
    }
    if year_from is not None or year_to is not None:
        params["datetype"] = "pdat"
        params["mindate"] = f"{int(year_from):04d}" if year_from is not None else "1900"
        params["maxdate"] = f"{int(year_to):04d}" if year_to is not None else "3000"

    response = requests.get(ESEARCH_URL, params=params, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.text)

    fatal_error_text = _find_fatal_error_text(root)
    if fatal_error_text:
        raise PubMedError(f"PubMed esearch error: {fatal_error_text}")

    count_text = _text(root, "Count")
    count = int(count_text) if count_text and count_text.isdigit() else 0

    id_list_el = root.find("IdList")
    pmids = []
    if id_list_el is not None:
        pmids = [id_el.text.strip() for id_el in id_list_el.findall("Id") if id_el.text]

    if count > 0 and pmids:
        # Usable results resolved -- an accompanying ErrorList (e.g.
        # PhraseNotFound for one sub-term of an OR/field-tag query) is
        # merely advisory and must not block real results.
        return fetch(pmids)

    advisory_error_text = _find_advisory_error_text(root)
    if advisory_error_text:
        raise PubMedError(f"PubMed esearch error: {advisory_error_text}")

    if count == 0:
        return []

    raise PubMedError(
        f"PubMed esearch reported Count={count} but returned no PMIDs "
        "(missing/empty IdList) -- treating as an error, not a real "
        "zero-hit result"
    )


def fetch(pmids):
    """Fetch full records for explicit PMIDs via efetch, returning normalized dicts."""
    if not pmids:
        return []

    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    }

    response = requests.get(EFETCH_URL, params=params, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.text)
    articles = root.findall(".//PubmedArticle")

    return [_parse_article(article) for article in articles]


def _parse_authors(article_el):
    authors = []
    author_list = article_el.find("AuthorList")
    if author_list is None:
        return authors

    for author_el in author_list.findall("Author"):
        last = _text(author_el, "LastName")
        fore = _text(author_el, "ForeName") or _text(author_el, "Initials")
        if last and fore:
            authors.append(f"{fore} {last}")
        elif last:
            authors.append(last)
        else:
            collective = _text(author_el, "CollectiveName")
            if collective:
                authors.append(collective)

    return authors


def _parse_year(article_el):
    pub_date = article_el.find("Journal/JournalIssue/PubDate")
    if pub_date is None:
        return None

    year_text = _text(pub_date, "Year")
    if year_text and year_text.isdigit():
        return int(year_text)

    medline_date = _text(pub_date, "MedlineDate")
    if medline_date and medline_date[:4].isdigit():
        return int(medline_date[:4])

    return None


def _parse_doi(article, article_el):
    for eloc in article_el.findall("ELocationID"):
        if eloc.get("EIdType") == "doi" and eloc.text:
            return eloc.text.strip()

    article_id_list = article.find("PubmedData/ArticleIdList")
    if article_id_list is not None:
        for article_id in article_id_list.findall("ArticleId"):
            if article_id.get("IdType") == "doi" and article_id.text:
                return article_id.text.strip()

    return None


def _parse_abstract(article_el):
    abstract_el = article_el.find("Abstract")
    if abstract_el is None:
        return None

    parts = [
        " ".join(abstract_text.text.split())
        for abstract_text in abstract_el.findall("AbstractText")
        if abstract_text.text
    ]
    return " ".join(parts) if parts else None


def _parse_article(article):
    medline = article.find("MedlineCitation")
    pmid = _text(medline, "PMID")
    article_el = medline.find("Article")

    title = _text(article_el, "ArticleTitle")
    venue = _text(article_el, "Journal/Title")

    return {
        "id": pmid,
        "source": "pubmed",
        "title": title,
        "authors": _parse_authors(article_el),
        "year": _parse_year(article_el),
        "venue": venue,
        "doi": _parse_doi(article, article_el),
        "abstract": _parse_abstract(article_el),
    }
