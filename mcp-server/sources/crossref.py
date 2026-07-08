"""CrossRef source: search via the CrossRef REST ``/works`` endpoint.

As with arxiv.py, ``query`` is handed to ``requests`` untouched via the
``params=`` dict for single-pass percent-encoding; we never pre-urlencode it
ourselves.

We always send a ``mailto`` param identifying this integration. CrossRef's
"polite pool" gives faster and more reliable rate limits to identified
callers -- omitting it (as an anonymous caller) risks being deprioritized or
throttled under load. This is a documented CrossRef API convention, not
authentication.

CrossRef abstracts are supplied as raw JATS XML fragments (e.g.
``<jats:p>...</jats:p>``), unlike the plain-text abstracts from the other
sources. We strip the JATS tags with a light regex so the returned abstract
is plain-ish text consistent with arxiv/pubmed -- this is not a full XML
parse, just tag removal, since JATS abstracts here are simple markup, not
attacker-controlled documents.
"""

import re

import requests

_JATS_TAG_RE = re.compile(r"</?jats:[a-zA-Z0-9]+[^>]*>")


def _strip_jats(text):
    if not text:
        return text
    stripped = _JATS_TAG_RE.sub("", text)
    return " ".join(stripped.split())

CROSSREF_API_URL = "https://api.crossref.org/works"
POLITE_MAILTO = "research-powers@users.noreply.github.com"
MAX_LIMIT = 100


def _parse_authors(item):
    authors = []
    for author in item.get("author") or []:
        given = author.get("given")
        family = author.get("family")
        if given and family:
            authors.append(f"{given} {family}")
        elif family:
            authors.append(family)
        elif author.get("name"):
            authors.append(author["name"])
    return authors


def _parse_year(item):
    issued = item.get("issued") or {}
    date_parts = issued.get("date-parts") or []
    if date_parts and date_parts[0]:
        return date_parts[0][0]
    return None


def _parse_item(item):
    doi = item.get("DOI")

    titles = item.get("title") or []
    title = titles[0] if titles else None

    venues = item.get("container-title") or []
    venue = venues[0] if venues else None

    return {
        "id": doi,
        "source": "crossref",
        "title": title,
        "authors": _parse_authors(item),
        "year": _parse_year(item),
        "venue": venue,
        "doi": doi,
        "abstract": _strip_jats(item.get("abstract")),
    }


def search(query, year_from=None, year_to=None, limit=20):
    """Search CrossRef's ``/works`` for ``query``, returning normalized dicts.

    year_from/year_to, when provided, become a
    ``filter=from-pub-date:YYYY-01-01,until-pub-date:YYYY-12-31`` clause.
    """
    limit = max(1, min(int(limit), MAX_LIMIT))

    params = {
        "query": query,
        "rows": limit,
        "mailto": POLITE_MAILTO,
    }

    filters = []
    if year_from is not None:
        filters.append(f"from-pub-date:{int(year_from):04d}-01-01")
    if year_to is not None:
        filters.append(f"until-pub-date:{int(year_to):04d}-12-31")
    if filters:
        params["filter"] = ",".join(filters)

    response = requests.get(CROSSREF_API_URL, params=params, timeout=30)
    response.raise_for_status()

    payload = response.json()
    items = (payload.get("message") or {}).get("items") or []

    return [_parse_item(item) for item in items]
