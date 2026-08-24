from __future__ import annotations

from rag_citation_lab.pipeline import RagLab


def test_in_corpus_question_answers_and_cites_chunk_ids(lab: RagLab) -> None:
    result = lab.ask("What is the refund window of 14 calendar days?")
    retrieved_ids = {hit.chunk.id for hit in result.hits}
    assert result.hits, "expected lexical hits on the fixture corpus"
    assert result.answer.status == "answered"
    assert result.answer.citations
    assert set(result.answer.citations) <= retrieved_ids
    assert any(chunk_id.startswith("refund-window:") for chunk_id in result.answer.citations)


def test_empty_retrieval_refuses(lab: RagLab) -> None:
    result = lab.ask("What is the company's NPS and quantum entanglement recipe?")
    assert result.hits == ()
    assert result.answer.status == "refused"
    assert result.answer.reason == "empty_retrieval"
    assert result.answer.citations == ()


def test_ask_result_log_includes_retrieval(lab: RagLab) -> None:
    payload = lab.ask("How long are chat transcripts kept for 30 days?").as_log()
    assert payload["status"] == "answered"
    assert payload["citations"]
    assert payload["retrieval"]
    cited = set(payload["citations"])
    retrieved = {row["id"] for row in payload["retrieval"]}
    assert cited <= retrieved
