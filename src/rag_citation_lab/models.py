from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Never

AnswerStatus = Literal["answered", "refused"]
RefuseReason = Literal["empty_retrieval", "missing_citations"]

REFUSE_TEXT: dict[RefuseReason, str] = {
    "empty_retrieval": "I cannot answer. Retrieval returned no chunks from the corpus.",
    "missing_citations": "I cannot answer. The draft did not cite a retrieved chunk.",
}


def assert_never(value: Never) -> Never:
    raise RuntimeError(f"unhandled variant: {value}")


@dataclass(frozen=True)
class Chunk:
    """One addressable slice of a markdown file."""

    id: str
    source: str
    text: str


@dataclass(frozen=True)
class RetrievalHit:
    chunk: Chunk
    score: float


@dataclass(frozen=True)
class GeneratedDraft:
    """What a generator claims. The answerer still filters citations."""

    text: str
    citations: tuple[str, ...]


@dataclass(frozen=True)
class Answer:
    """Grounded reply or an explicit refusal.

    An answered result must cite at least one chunk id. A refused result
    cites nothing. The constructor is the contract; tests rely on it.
    """

    status: AnswerStatus
    text: str
    citations: tuple[str, ...]
    reason: RefuseReason | None = None

    def __post_init__(self) -> None:
        if self.status == "answered":
            if not self.citations:
                raise ValueError("answered requires at least one citation")
            if self.reason is not None:
                raise ValueError("answered must not carry a refuse reason")
            return
        if self.status == "refused":
            if self.citations:
                raise ValueError("refused answers cannot cite")
            if self.reason is None:
                raise ValueError("refused requires a reason")
            return
        assert_never(self.status)

    @staticmethod
    def answered(text: str, citations: tuple[str, ...]) -> Answer:
        return Answer(status="answered", text=text, citations=citations)

    @staticmethod
    def refuse(reason: RefuseReason, text: str | None = None) -> Answer:
        return Answer(
            status="refused",
            text=text if text is not None else REFUSE_TEXT[reason],
            citations=(),
            reason=reason,
        )

    def as_log(self) -> dict[str, object]:
        return {
            "status": self.status,
            "text": self.text,
            "citations": list(self.citations),
            "reason": self.reason,
        }
