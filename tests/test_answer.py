from __future__ import annotations

import pytest

from rag_citation_lab.answer import GroundedAnswerer
from rag_citation_lab.models import Answer, Chunk, GeneratedDraft, RetrievalHit


class _SilentGenerator:
    def generate(self, question: str, hits: object) -> GeneratedDraft:
        return GeneratedDraft("Trust me, refunds are forever.", ())


class _LyingGenerator:
    def generate(self, question: str, hits: object) -> GeneratedDraft:
        return GeneratedDraft("Paris is the capital.", ("invented:999",))


def _hit(chunk_id: str = "refund-window:001") -> RetrievalHit:
    return RetrievalHit(
        chunk=Chunk(id=chunk_id, source="refund-window.md", text="Refunds close after 14 days."),
        score=2.0,
    )


def test_empty_retrieval_refuses() -> None:
    answer = GroundedAnswerer().answer("anything", ())
    assert answer.status == "refused"
    assert answer.reason == "empty_retrieval"
    assert answer.citations == ()


def test_extractive_answer_cites_retrieved_chunk_ids() -> None:
    hits = (_hit("refund-window:001"), _hit("refund-window:002"))
    answer = GroundedAnswerer().answer("refund window", hits)
    assert answer.status == "answered"
    assert answer.citations == ("refund-window:001", "refund-window:002")
    assert "refund-window:001" in answer.text


def test_draft_without_citations_is_refused() -> None:
    answer = GroundedAnswerer(_SilentGenerator()).answer("refund", (_hit(),))
    assert answer.status == "refused"
    assert answer.reason == "missing_citations"
    assert answer.citations == ()


def test_invented_citation_is_dropped_and_refused() -> None:
    answer = GroundedAnswerer(_LyingGenerator()).answer("capital", (_hit(),))
    assert answer.status == "refused"
    assert answer.reason == "missing_citations"


def test_answered_without_citations_is_illegal() -> None:
    with pytest.raises(ValueError, match="citation"):
        Answer.answered("looks grounded", ())


def test_refused_cannot_cite() -> None:
    with pytest.raises(ValueError, match="cannot cite"):
        Answer(status="refused", text="no", citations=("x:001",), reason="empty_retrieval")
