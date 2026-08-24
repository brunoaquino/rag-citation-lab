from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from rag_citation_lab.answer import GroundedAnswerer
from rag_citation_lab.chunk import load_markdown_dir
from rag_citation_lab.models import Answer, Chunk, RetrievalHit
from rag_citation_lab.retrieve import InMemoryIndex


@dataclass(frozen=True)
class AskResult:
    answer: Answer
    hits: tuple[RetrievalHit, ...]

    def as_log(self) -> dict[str, object]:
        payload = self.answer.as_log()
        payload["retrieval"] = [
            {"id": hit.chunk.id, "source": hit.chunk.source, "score": hit.score} for hit in self.hits
        ]
        return payload


class RagLab:
    """Chunk once, retrieve lexically, answer only from hits."""

    def __init__(
        self,
        chunks: Sequence[Chunk],
        *,
        answerer: GroundedAnswerer | None = None,
        top_k: int = 4,
        min_score: float = 1.0,
    ) -> None:
        self.chunks = tuple(chunks)
        self.index = InMemoryIndex(self.chunks)
        self.answerer = answerer or GroundedAnswerer()
        self.top_k = top_k
        self.min_score = min_score

    @classmethod
    def from_corpus(
        cls,
        root: Path,
        *,
        answerer: GroundedAnswerer | None = None,
        top_k: int = 4,
        min_score: float = 1.0,
    ) -> RagLab:
        return cls(
            load_markdown_dir(root),
            answerer=answerer,
            top_k=top_k,
            min_score=min_score,
        )

    def ask(self, question: str) -> AskResult:
        hits = self.index.search(question, top_k=self.top_k, min_score=self.min_score)
        return AskResult(answer=self.answerer.answer(question, hits), hits=hits)
