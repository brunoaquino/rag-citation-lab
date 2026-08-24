from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from rag_citation_lab.models import Answer, GeneratedDraft, RetrievalHit


class Generator(Protocol):
    def generate(self, question: str, hits: Sequence[RetrievalHit]) -> GeneratedDraft: ...


class ExtractiveGenerator:
    """Stitch retrieved excerpts. No model call. Citations are the hit ids."""

    def generate(self, question: str, hits: Sequence[RetrievalHit]) -> GeneratedDraft:
        del question
        lines = ["From the retrieved corpus:"]
        citations: list[str] = []
        for hit in hits:
            excerpt = _first_line(hit.chunk.text)
            lines.append(f"- [{hit.chunk.id}] {excerpt}")
            citations.append(hit.chunk.id)
        return GeneratedDraft(text="\n".join(lines), citations=tuple(citations))


class GroundedAnswerer:
    """Refuse empty retrieval. Drop citations the index did not return.

    A generator is a draft, not a source of truth. If the draft cites
    nothing that was retrieved, the answer is a refusal — not a guess.
    """

    def __init__(self, generator: Generator | None = None) -> None:
        self.generator = generator or ExtractiveGenerator()

    def answer(self, question: str, hits: Sequence[RetrievalHit]) -> Answer:
        if not hits:
            return Answer.refuse("empty_retrieval")
        allowed = {hit.chunk.id for hit in hits}
        draft = self.generator.generate(question, hits)
        cited = tuple(chunk_id for chunk_id in draft.citations if chunk_id in allowed)
        if not cited:
            return Answer.refuse("missing_citations")
        return Answer.answered(draft.text, cited)


def _first_line(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped[:240]
    return text.strip()[:240]
