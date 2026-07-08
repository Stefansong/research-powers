"""arXiv source: search via the arXiv Atom API.

Encoding note: we build the query as plain words joined with a literal
" AND " and hand the whole thing to ``requests`` via the ``params=`` dict.
requests is solely responsible for percent-encoding the request (spaces
become "+" per application/x-www-form-urlencoded rules for query strings).
We never manually insert "+" or pre-urlencode the string ourselves — doing
so would cause requests to re-encode our literal "+" into "%2B", corrupting
the query (this is the double-encoding bug this module must avoid).
"""

import xml.etree.ElementTree as ET

import requests

ARXIV_API_URL = "http://export.arxiv.org/api/query"
ATOM_NS = "{http://www.w3.org/2005/Atom}"
MAX_LIMIT = 100


def _text(entry, tag):
    el = entry.find(f"{ATOM_NS}{tag}")
    return el.text.strip() if el is not None and el.text else None


def _parse_entry(entry):
    raw_id = _text(entry, "id") or ""
    arxiv_id = raw_id.rsplit("/", 1)[-1] if raw_id else None

    title = _text(entry, "title")
    if title:
        title = " ".join(title.split())

    authors = []
    for author_el in entry.findall(f"{ATOM_NS}author"):
        name_el = author_el.find(f"{ATOM_NS}name")
        if name_el is not None and name_el.text:
            authors.append(name_el.text.strip())

    published = _text(entry, "published")
    year = int(published[:4]) if published and published[:4].isdigit() else None

    summary = _text(entry, "summary")
    abstract = " ".join(summary.split()) if summary else None

    return {
        "id": arxiv_id,
        "source": "arxiv",
        "title": title,
        "authors": authors,
        "year": year,
        "venue": "arXiv",
        "doi": None,
        "abstract": abstract,
    }


def search(query, year_from=None, year_to=None, limit=20):
    """Search arXiv for ``query``, returning a list of normalized dicts.

    year_from/year_to, when provided, are translated into arXiv's
    ``submittedDate:[<from> TO <to>]`` clause (12-digit YYYYMMDDTTTT
    timestamps) and ANDed onto the search query before it is handed to
    ``requests`` for encoding.
    """
    limit = max(1, min(int(limit), MAX_LIMIT))

    terms = query.split()
    search_query = " AND ".join(f"all:{term}" for term in terms) if terms else query

    if year_from is not None or year_to is not None:
        from_ts = f"{int(year_from):04d}01010000" if year_from is not None else "190001010000"
        to_ts = f"{int(year_to):04d}12312359" if year_to is not None else "299912312359"
        search_query = f"{search_query} AND submittedDate:[{from_ts} TO {to_ts}]"

    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": limit,
    }

    response = requests.get(ARXIV_API_URL, params=params, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.text)
    entries = root.findall(f"{ATOM_NS}entry")

    return [_parse_entry(entry) for entry in entries]
