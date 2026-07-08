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

# Scalar/list fields eligible for cross-source backfill on a dedup collision.
# "source" is deliberately excluded -- it is computed separately as the
# "+".join of every hitting source (see dedupe_and_merge).
_MERGE_FIELDS = ("id", "title", "year", "venue", "doi", "abstract", "authors")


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


def _is_empty(value):
    """True for None, "", whitespace-only strings, and empty lists/tuples --
    i.e. any value that should NOT block a lower-priority source's backfill."""
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple)):
        return not value
    return False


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
            priority on a dedup collision.

    On a dedup collision (same DOI case-insensitively, or same normalized
    title+year when no DOI), the sources are merged rather than the earlier
    source winning outright:
      - Each scalar/list field in ``_MERGE_FIELDS`` takes the value from the
        highest-priority (earliest in ``source_order``) hitting source that
        has a non-empty value for it, backfilling from lower-priority
        sources when the higher-priority source's value is missing/empty.
      - ``source`` is set to ``"+".join(...)`` of every hitting source, in
        ``source_order`` order (e.g. ``"pubmed+crossref"``). A single-source
        hit keeps just that one source name, unchanged.

    Returns:
        (merged, per_source_totals) where ``merged`` is the deduplicated
        list of paper dicts (order: source priority, then original
        per-source order) and ``per_source_totals`` is
        ``{source: count_returned}`` -- the *raw*, pre-dedup count of items
        that source returned (0 for a source that errored or is missing).
    """
    per_source_totals = {}
    merged = []
    key_to_record = {}
    key_to_sources = {}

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

            if key not in key_to_record:
                record = dict(item)
                key_to_record[key] = record
                key_to_sources[key] = [source]
                merged.append(record)
                continue

            record = key_to_record[key]
            if source not in key_to_sources[key]:
                key_to_sources[key].append(source)
            for field in _MERGE_FIELDS:
                if _is_empty(record.get(field)) and not _is_empty(item.get(field)):
                    record[field] = item.get(field)

    for key, record in key_to_record.items():
        record["source"] = "+".join(key_to_sources[key])

    return merged, per_source_totals
