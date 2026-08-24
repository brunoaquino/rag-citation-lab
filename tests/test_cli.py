from __future__ import annotations

import json
from pathlib import Path

from rag_citation_lab.__main__ import main

from tests.paths import CORPUS


def test_cli_answers_in_corpus_question(capsys: object) -> None:
    code = main(["--corpus", str(CORPUS), "What is the refund window of 14 calendar days?"])
    out = json.loads(capsys.readouterr().out)
    assert code == 0
    assert out["status"] == "answered"
    assert out["citations"]


def test_cli_refuses_empty_retrieval(capsys: object) -> None:
    code = main(["--corpus", str(CORPUS), "quantum entanglement recipe for NPS"])
    out = json.loads(capsys.readouterr().out)
    assert code == 1
    assert out["status"] == "refused"
    assert out["reason"] == "empty_retrieval"


def test_cli_missing_corpus_raises() -> None:
    missing = Path("/tmp/rag-citation-lab-missing-corpus")
    try:
        main(["--corpus", str(missing), "refund"])
    except FileNotFoundError as error:
        assert "corpus directory not found" in str(error)
        return
    raise AssertionError("expected FileNotFoundError")
