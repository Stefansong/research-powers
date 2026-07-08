"""Citation format converters: RIS (.ris) / BibTeX (.bib) / EndNote tagged (.enw).

Used by ``server.py``'s ``export_citations`` tool, and standalone as a CLI
fallback for when the research-search MCP server is unavailable (see
``skills/citation-export/SKILL.md``'s "MCP 不可用时降级 CLI" path):

    python3 converters.py --format ris --in refs.json --out out.ris

``--in`` takes a JSON file containing a list of article dicts in the
plugin-wide uniform schema (``{id, source, title, authors, year, venue, doi,
abstract}`` -- the same shape ``get_metadata`` returns under ``articles``).
"""

import argparse
import json
import re

VALID_FORMATS = ("ris", "bibtex", "enw")


def _authors(article):
    return article.get("authors") or []


def to_ris(articles):
    """Render articles as RIS (Research Information Systems) records."""
    blocks = []
    for article in articles:
        lines = ["TY  - JOUR"]
        for author in _authors(article):
            lines.append(f"AU  - {author}")
        if article.get("title"):
            lines.append(f"TI  - {article['title']}")
        if article.get("year"):
            lines.append(f"PY  - {article['year']}")
        if article.get("venue"):
            lines.append(f"JO  - {article['venue']}")
        if article.get("doi"):
            lines.append(f"DO  - {article['doi']}")
        if article.get("abstract"):
            lines.append(f"AB  - {article['abstract']}")
        lines.append("ER  - ")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def _first_word(title):
    words = re.findall(r"[A-Za-z0-9]+", title or "")
    return words[0] if words else "Untitled"


def _bibtex_key_base(article):
    authors = _authors(article)
    last_name = authors[0].split()[-1] if authors and authors[0].split() else "Unknown"
    last_name = re.sub(r"[^A-Za-z0-9]", "", last_name) or "Unknown"
    year = article.get("year") if article.get("year") is not None else "nd"
    first_word = _first_word(article.get("title"))
    return f"{last_name}{year}{first_word}"


def to_bibtex(articles):
    """Render articles as BibTeX ``@article`` entries.

    Keys are an "author+year+first word of title" slug (per
    citation-export SKILL.md). A key collision within the same batch is
    *renamed* (a numeric suffix is appended), never silently overwritten.
    """
    blocks = []
    used_keys = {}
    for article in articles:
        base_key = _bibtex_key_base(article)
        count = used_keys.get(base_key, 0) + 1
        used_keys[base_key] = count
        key = base_key if count == 1 else f"{base_key}-{count}"

        fields = []
        authors = _authors(article)
        if authors:
            fields.append(f"  author = {{{' and '.join(authors)}}}")
        if article.get("title"):
            fields.append(f"  title = {{{article['title']}}}")
        if article.get("year"):
            fields.append(f"  year = {{{article['year']}}}")
        if article.get("venue"):
            fields.append(f"  journal = {{{article['venue']}}}")
        if article.get("doi"):
            fields.append(f"  doi = {{{article['doi']}}}")

        body = ",\n".join(fields)
        blocks.append(f"@article{{{key},\n{body}\n}}")
    return "\n\n".join(blocks) + "\n"


def to_enw(articles):
    """Render articles as EndNote tagged/Refer (.enw) records."""
    blocks = []
    for article in articles:
        lines = ["%0 Journal Article"]
        for author in _authors(article):
            lines.append(f"%A {author}")
        if article.get("title"):
            lines.append(f"%T {article['title']}")
        if article.get("year"):
            lines.append(f"%D {article['year']}")
        if article.get("venue"):
            lines.append(f"%J {article['venue']}")
        if article.get("doi"):
            lines.append(f"%R {article['doi']}")
        if article.get("abstract"):
            lines.append(f"%X {article['abstract']}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


_FORMATTERS = {"ris": to_ris, "bibtex": to_bibtex, "enw": to_enw}


def render(articles, fmt):
    """Dispatch to the right formatter for ``fmt`` (one of VALID_FORMATS)."""
    formatter = _FORMATTERS.get(fmt)
    if formatter is None:
        raise ValueError(
            f"unsupported format: {fmt!r} (expected one of {VALID_FORMATS})"
        )
    return formatter(articles)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert a JSON array of article records to a citation file "
        "(ris/bibtex/enw) -- offline CLI fallback for export_citations."
    )
    parser.add_argument("--format", required=True, choices=VALID_FORMATS)
    parser.add_argument("--in", dest="input_path", required=True, help="path to refs.json")
    parser.add_argument("--out", dest="output_path", required=True, help="path to write the rendered citations")
    args = parser.parse_args(argv)

    with open(args.input_path, encoding="utf-8") as f:
        articles = json.load(f)

    content = render(articles, args.format)

    with open(args.output_path, "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    main()
