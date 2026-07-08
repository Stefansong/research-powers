"""Dedup + merge + source-priority ordering for fanned-out multi-source search.

``dedupe_and_merge`` is the single place that reconciles the results of
calling all four sources (arxiv/pubmed/crossref/semanticscholar) for the same
query. It is deliberately tolerant of the three distinct "a source failed"
shapes those modules can hand back to a caller (see server.py's fan-out and
each source module's own docstring for the full rationale):

  1. arxiv.py / crossref.py raise ``requests.HTTPError`` on an API error.
  2. pubmed.py raises a typed ``PubMedError``.
  3. semanticscholar.py *returns* ``{"error": ..., "detail": ...}`` (a dict,
     not a list) on a 429 or network failure -- it does not raise.

Callers (server.py) catch (1) and (2) with a per-source ``try/except`` and
store the caught exception *instance* in ``results_by_source`` rather than
letting it propagate; (3) already arrives as a dict with no exception
involved. So by the time ``dedupe_and_merge`` sees ``results_by_source``, an
errored source's value is "anything that is not a ``list``" -- a dict, an
``Exception`` instance, ``None``, etc. We treat all of those uniformly as
"this source contributed nothing", so one source failing can never crash the
merge or corrupt the other sources' results.
"""

import re

_TITLE_PUNCT_RE = re.compile(r"[^\w\s]", re.UNICODE)


def _normalize_title(title):
    if not title:
        return ""
    stripped = _TITLE_PUNCT_RE.sub("", title.lower())
    return " ".join(stripped.split())


def _dedupe_key(item):
    doi = (item.get("doi") or "").strip().lower()
    if doi:
        return ("doi", doi)
    return ("title_year", _normalize_title(item.get("title")), item.get("year"))


def dedupe_and_merge(results_by_source, source_order):
    """Merge per-source result lists into one deduplicated list.

    Args:
        results_by_source: mapping of source name -> either a ``list[dict]``
            of normalized paper dicts (success, possibly empty), or anything
            else (a ``dict`` such as ``{"error": ...}``, an ``Exception``
            instance, ``None``, ...) representing that source's call having
            failed. Sources absent from this mapping entirely are treated
            the same as a failure (0 contribution).
        source_order: list of source names defining both (a) which sources
            are considered / reported in ``per_source_totals`` and (b)
            priority on a dedup collision -- the source listed earlier wins
            and its copy of the item is kept.

    Returns:
        (merged, per_source_totals) where ``merged`` is the deduplicated
        list of paper dicts (order: source priority, then original
        per-source order) and ``per_source_totals`` is
        ``{source: count_returned}`` -- the *raw*, pre-dedup count of items
        that source returned (0 for a source that errored or is missing).
    """
    per_source_totals = {}
    merged = []
    seen_keys = set()

    for source in source_order:
        items = results_by_source.get(source)

        if not isinstance(items, list):
            # Covers all three error shapes uniformly: a {"error": ...}
            # dict, a caught Exception instance, None, or any other
            # non-list value a caller might have stored for a failed
            # source. None of these are real results.
            per_source_totals[source] = 0
            continue

        per_source_totals[source] = len(items)

        for item in items:
            key = _dedupe_key(item)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            merged.append(item)

    return merged, per_source_totals
