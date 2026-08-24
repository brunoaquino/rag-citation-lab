from __future__ import annotations

import re
from collections.abc import Sequence

from rag_citation_lab.models import Chunk, RetrievalHit

_TOKEN = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "do",
        "does",
        "for",
        "from",
        "how",
        "i",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "the",
        "to",
        "we",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
    }
)


def tokenize(text: str) -> tuple[str, ...]:
    return tuple(token for token in _TOKEN.findall(text.lower()) if token not in _STOP and len(token) > 1)


class InMemoryIndex:
    """Lexical posting list over chunks. No embedding vendor. No paid store."""

    def __init__(self, chunks: Sequence[Chunk]) -> None:
        self.chunks = tuple(chunks)
        self._by_id = {chunk.id: chunk for chunk in self.chunks}
        postings: dict[str, set[str]] = {}
        for chunk in self.chunks:
            for term in set(tokenize(chunk.text)):
                postings.setdefault(term, set()).add(chunk.id)
        self._postings = postings

    def search(self, query: str, *, top_k: int = 4, min_score: float = 1.0) -> tuple[RetrievalHit, ...]:
        if top_k <= 0:
            raise ValueError("top_k must be > 0")
        terms = tokenize(query)
        if not terms:
            return ()
        scores: dict[str, float] = {}
        for term in terms:
            for chunk_id in self._postings.get(term, ()):
                scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0
        ranked = sorted(
            ((chunk_id, score) for chunk_id, score in scores.items() if score >= min_score),
            key=lambda item: (-item[1], item[0]),
        )
        return tuple(
            RetrievalHit(chunk=self._by_id[chunk_id], score=score) for chunk_id, score in ranked[:top_k]
        )
