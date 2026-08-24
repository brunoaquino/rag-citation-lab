from __future__ import annotations

import pytest

from rag_citation_lab.pipeline import RagLab

from tests.paths import CORPUS


@pytest.fixture
def lab() -> RagLab:
    return RagLab.from_corpus(CORPUS)
