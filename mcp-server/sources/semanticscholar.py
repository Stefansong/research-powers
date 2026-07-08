"""Semantic Scholar source: search via the S2 Graph API, plus a
recommendations-based ``related()`` lookup.

As with arxiv.py/pubmed.py/crossref.py, ``query`` is handed to ``requests``
untouched via the ``params=`` dict for single-pass percent-encoding; we never
pre-urlencode it ourselves.

Both endpoints are requested with an explicit ``fields=`` param
(``title,authors,year,venue,externalIds,abstract``) so the response always
carries everything ``_parse_paper`` needs to build the uniform schema.

year_from/year_to are translated into S2's single ``year`` param, which
accepts a ``YYYY-YYYY`` range or an open-ended ``YYYY-``/``-YYYY`` form; the
param is omitted entirely when neither bound is given.

Error handling convention (this is the one detail where this module
deliberately differs from its siblings): unlike pubmed.py, which raises a
typed ``PubMedError`` on an API-reported problem, and arxiv.py/crossref.py,
which let ``response.raise_for_status()`` propagate straight up, Semantic
Scholar's public (unauthenticated) API is aggressively rate-limited -- a 429
here is a routine, expected operating condition, not an exceptional one that
should crash a caller mid-search. Per this task's brief ("429 返回结构化错误而
非崩溃"), ``search()`` and ``related()`` do NOT raise on a 429 response, and
do NOT raise on a request-level network error
(``requests.exceptions.RequestException``, e.g. connection failure/timeout).
Both are caught and turned into a single structured-error return value:

    {"error": "rate_limited", "detail": <response body text>}
    {"error": "request_failed", "detail": <exception message>}

On success, both functions still return ``list[dict]`` in the same uniform
schema as the other sources (``{id, source, title, authors, year, venue,
doi, abstract}``). Callers (server.py) must check
``isinstance(result, dict) and "error" in result`` before treating a
response as a results list -- the return type is genuinely one-of-two-shapes
by design, not an accident.
"""

import logging

import requests

logger = logging.getLogger(__name__)

S2_SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
S2_RECOMMENDATIONS_URL = (
    "https://api.semanticscholar.org/recommendations/v1/papers/forpaper/{paper_id}"
)
FIELDS = "title,authors,year,venue,externalIds,abstract"
MAX_LIMIT = 100


def _parse_authors(paper):
    return [author["name"] for author in paper.get("authors") or [] if author.get("name")]


def _parse_paper(paper):
    external_ids = paper.get("externalIds") or {}

    return {
        "id": paper.get("paperId"),
        "source": "semanticscholar",
        "title": paper.get("title"),
        "authors": _parse_authors(paper),
        "year": paper.get("year"),
        "venue": paper.get("venue") or None,
        "doi": external_ids.get("DOI"),
        "abstract": paper.get("abstract"),
    }


def _year_range_param(year_from, year_to):
    """Build S2's single ``year`` range param, or ``None`` if unbounded."""
    if year_from is None and year_to is None:
        return None
    if year_from is not None and year_to is not None:
        return f"{int(year_from)}-{int(year_to)}"
    if year_from is not None:
        return f"{int(year_from)}-"
    return f"-{int(year_to)}"


def _get(url, params):
    """Shared GET + 429/network-error handling for search() and related().

    Returns the parsed ``requests.Response`` on success (2xx), or a
    structured ``{"error": ...}`` dict -- see module docstring for the
    chosen error convention.
    """
    try:
        response = requests.get(url, params=params, timeout=30)
    except requests.exceptions.RequestException as exc:
        logger.warning("Semantic Scholar request to %s failed: %s", url, exc)
        return {"error": "request_failed", "detail": str(exc)}

    if response.status_code == 429:
        logger.warning("Semantic Scholar rate-limited (429) on %s", url)
        return {"error": "rate_limited", "detail": response.text}

    response.raise_for_status()
    return response


def search(query, year_from=None, year_to=None, limit=20):
    """Search Semantic Scholar for ``query``, returning normalized dicts.

    On a 429 (rate limit) or a network-level failure, returns a structured
    ``{"error": ...}`` dict instead of raising -- see module docstring.
    """
    limit = max(1, min(int(limit), MAX_LIMIT))

    params = {
        "query": query,
        "fields": FIELDS,
        "limit": limit,
    }
    year_param = _year_range_param(year_from, year_to)
    if year_param is not None:
        params["year"] = year_param

    response = _get(S2_SEARCH_URL, params)
    if isinstance(response, dict):
        return response

    payload = response.json()
    papers = payload.get("data") or []
    return [_parse_paper(paper) for paper in papers]


def related(paper_id, limit=10):
    """Fetch S2's recommended-papers for ``paper_id``, returning normalized dicts.

    On a 429 (rate limit) or a network-level failure, returns a structured
    ``{"error": ...}`` dict instead of raising -- see module docstring.
    """
    limit = max(1, min(int(limit), MAX_LIMIT))

    url = S2_RECOMMENDATIONS_URL.format(paper_id=paper_id)
    params = {
        "fields": FIELDS,
        "limit": limit,
    }

    response = _get(url, params)
    if isinstance(response, dict):
        return response

    payload = response.json()
    papers = payload.get("recommendedPapers") or []
    return [_parse_paper(paper) for paper in papers]
