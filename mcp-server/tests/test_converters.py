"""Tests for converters.py: RIS / BibTeX / EndNote(.enw) generation.

converters.py must also work as a standalone CLI fallback (see
skills/citation-export/SKILL.md's "MCP 不可用时降级 CLI" path):

    python3 converters.py --format ris --in refs.json --out out.ris

so this file exercises both the plain Python functions and the CLI.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

import converters

ARTICLES = [
    {
        "id": "10.1/abc",
        "source": "crossref",
        "title": "Deep Learning for Radiology",
        "authors": ["Jane Smith", "John Doe"],
        "year": 2021,
        "venue": "Journal of Medical AI",
        "doi": "10.1/abc",
        "abstract": "We propose a deep learning system.",
    },
    {
        "id": "12345",
        "source": "pubmed",
        "title": "A Second Paper",
        "authors": ["Alice Author"],
        "year": 2019,
        "venue": "Some Journal",
        "doi": None,
        "abstract": None,
    },
]


def test_to_ris_has_required_markers():
    content = converters.to_ris(ARTICLES)
    assert "TY  - JOUR" in content
    assert "AU  - Jane Smith" in content
    assert "TI  - Deep Learning for Radiology" in content
    assert "PY  - 2021" in content
    assert "DO  - 10.1/abc" in content
    assert "ER  -" in content
    # second article (no DOI) must not emit a DO line but still emits the rest
    assert "TI  - A Second Paper" in content


def test_to_bibtex_has_required_markers():
    content = converters.to_bibtex(ARTICLES)
    assert "@article{" in content
    assert "title = {Deep Learning for Radiology}" in content
    assert "author = {Jane Smith and John Doe}" in content
    assert "year = {2021}" in content
    assert "doi = {10.1/abc}" in content


def test_to_bibtex_key_is_author_year_firstword_slug():
    content = converters.to_bibtex(ARTICLES)
    # "author+year+first word of title" slug, per citation-export SKILL.md
    assert "@article{Smith2021Deep," in content


def test_to_bibtex_key_collision_renames_not_overwrites():
    dup = [
        {
            "id": "a",
            "source": "crossref",
            "title": "Deep Learning Networks",
            "authors": ["Jane Smith"],
            "year": 2021,
            "venue": "V1",
            "doi": "10.1/a",
            "abstract": None,
        },
        {
            "id": "b",
            "source": "arxiv",
            "title": "Deep Learning Systems",
            "authors": ["Jane Smith"],
            "year": 2021,
            "venue": "V2",
            "doi": "10.1/b",
            "abstract": None,
        },
    ]
    content = converters.to_bibtex(dup)
    keys = [line.split(",")[0][len("@article{"):] for line in content.splitlines() if line.startswith("@article{")]
    assert len(keys) == 2
    assert len(set(keys)) == 2, f"expected renamed (not overwritten) keys, got {keys}"


def test_to_enw_has_required_markers():
    content = converters.to_enw(ARTICLES)
    assert "%0 Journal Article" in content
    assert "%A Jane Smith" in content
    assert "%T Deep Learning for Radiology" in content
    assert "%D 2021" in content
    assert "%R 10.1/abc" in content


def test_render_dispatches_by_format():
    assert "TY  - JOUR" in converters.render(ARTICLES, "ris")
    assert "@article{" in converters.render(ARTICLES, "bibtex")
    assert "%0 Journal Article" in converters.render(ARTICLES, "enw")


def test_render_unsupported_format_raises():
    with pytest.raises(ValueError):
        converters.render(ARTICLES, "endnote-xml")


def test_cli_reads_json_writes_output_file(tmp_path):
    refs_path = tmp_path / "refs.json"
    out_path = tmp_path / "out.ris"
    refs_path.write_text(json.dumps(ARTICLES))

    converters_path = Path(__file__).resolve().parent.parent / "converters.py"
    result = subprocess.run(
        [
            sys.executable,
            str(converters_path),
            "--format",
            "ris",
            "--in",
            str(refs_path),
            "--out",
            str(out_path),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    assert out_path.exists()
    content = out_path.read_text()
    assert "TY  - JOUR" in content
