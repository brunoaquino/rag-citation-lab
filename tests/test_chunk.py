from __future__ import annotations

from rag_citation_lab.chunk import chunk_markdown, load_markdown_dir, source_prefix

from tests.paths import CORPUS


def test_chunk_ids_are_stable_and_prefixed() -> None:
    text = "# Title\n\n## First\n\nalpha\n\n## Second\n\nbeta\n"
    chunks = chunk_markdown("refund-window.md", text)
    assert [chunk.id for chunk in chunks] == [
        "refund-window:001",
        "refund-window:002",
        "refund-window:003",
    ]
    assert all(chunk.source == "refund-window.md" for chunk in chunks)


def test_source_prefix_flattens_nested_paths() -> None:
    assert source_prefix("policies/refund.md") == "policies-refund"


def test_empty_document_yields_no_chunks() -> None:
    assert chunk_markdown("empty.md", "   \n") == ()


def test_corpus_loads_markdown_files() -> None:
    chunks = load_markdown_dir(CORPUS)
    sources = {chunk.source for chunk in chunks}
    assert sources == {"refund-window.md", "incident-severity.md", "retention.md"}
    assert all(":" in chunk.id for chunk in chunks)
