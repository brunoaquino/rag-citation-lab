from __future__ import annotations

import argparse
import json
from pathlib import Path

from rag_citation_lab.models import assert_never
from rag_citation_lab.pipeline import RagLab


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ask a local markdown corpus. Empty retrieval refuses.",
    )
    parser.add_argument("question", help="Question to retrieve against the corpus.")
    parser.add_argument(
        "--corpus",
        type=Path,
        default=Path("corpus"),
        help="Directory of markdown files (default: ./corpus).",
    )
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args(argv)

    lab = RagLab.from_corpus(args.corpus, top_k=args.top_k)
    result = lab.ask(args.question)
    print(json.dumps(result.as_log(), indent=2))
    status = result.answer.status
    if status == "answered":
        return 0
    if status == "refused":
        return 1
    assert_never(status)


if __name__ == "__main__":
    raise SystemExit(main())
