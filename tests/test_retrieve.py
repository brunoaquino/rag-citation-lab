from __future__ import annotations

from rag_citation_lab.models import Chunk
from rag_citation_lab.retrieve import InMemoryIndex


def test_unrelated_query_returns_empty() -> None:
    index = InMemoryIndex(
        [
            Chunk(id="a:001", source="a.md", text="Refund window is 14 calendar days."),
        ]
    )
    assert index.search("quantum entanglement recipe") == ()


def test_overlapping_terms_rank_the_chunk() -> None:
    index = InMemoryIndex(
        [
            Chunk(id="refund:001", source="refund.md", text="A refund is accepted within 14 days."),
            Chunk(id="sev:001", source="sev.md", text="SEV1 pages the primary on a complete outage."),
        ]
    )
    hits = index.search("refund window 14 days")
    assert hits
    assert hits[0].chunk.id == "refund:001"
    assert hits[0].score >= 1.0


def test_blank_query_is_empty_retrieval() -> None:
    index = InMemoryIndex([Chunk(id="a:001", source="a.md", text="refund policy")])
    assert index.search("   ") == ()
    assert index.search("the and or") == ()
