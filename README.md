# rag-citation-lab

**The model is not allowed to invent what the index does not have.**
This repository is a RAG lab: chunk local markdown, retrieve in memory,
cite the chunk ids that were hit, and **refuse** when retrieval is empty.

Bruno Carvalho de Aquino — AI/Platform Engineer · DevOps · SRE

This is a lab-grade contract, not a retrieval benchmark. If a number is
not in a test, it is not a number. There is no recall or precision figure
here.

## Problem

A notebook RAG always answers. The prompt says "use the context", the
model is fluent, and the citation is a URL the index never returned.
Empty retrieval is treated as a soft hint. The operator then puts a
percentage on a slide.

The missing piece is a hard rule: no hits, no answer. An answer without
a retrieved chunk id is the same class of lie.

## Constraints

- Python 3.11+. Zero runtime dependencies. Typed public surface.
- Corpus is markdown on disk. The index is in-process. No paid vector
  database, no embedding vendor, no model call on the default path.
- Tests never open a network. They prove two things: empty retrieval
  refuses; an accepted answer cites chunk ids that were retrieved.
- Invented citation ids are dropped. A draft with none left is refused.
- No invented recall, precision, nDCG, or "grounded rate".

## Architecture

```
markdown files
    │
    ▼
chunker                 stable ids: refund-window:001
    │
    ▼
in-memory lexical index posting list, score = overlapping terms
    │
    ├── hits     → generator draft → keep citations ⊆ retrieved ids
    │                                   │
    │                                   ├── cited   → answered
    │                                   └── none    → refuse (missing_citations)
    └── empty    → refuse (empty_retrieval)
```

```python
from pathlib import Path

from rag_citation_lab import RagLab

lab = RagLab.from_corpus(Path("corpus"))
result = lab.ask("What is the refund window?")
# result.answer.status == "answered"
# result.answer.citations  → ("refund-window:00N", ...)

refused = lab.ask("What is the company's NPS?")
# refused.answer.status == "refused"
# refused.answer.reason == "empty_retrieval"
```

A generator is a draft. The answerer is the policy:

```python
from rag_citation_lab import GroundedAnswerer, RagLab
from rag_citation_lab.models import GeneratedDraft

class HallucinatingGenerator:
    def generate(self, question, hits):
        return GeneratedDraft("Paris is the capital.", ("invented:999",))

lab = RagLab.from_corpus(
    Path("corpus"),
    answerer=GroundedAnswerer(HallucinatingGenerator()),
)
# any question that retrieves still refuses: missing_citations
```

Short ADR: [`docs/adr-0001-refuse-when-retrieval-is-empty.md`](docs/adr-0001-refuse-when-retrieval-is-empty.md).

## What is in here

| Path | Role |
|---|---|
| `src/rag_citation_lab/chunk.py` | Markdown → headed chunks with stable ids |
| `src/rag_citation_lab/retrieve.py` | In-memory lexical index |
| `src/rag_citation_lab/answer.py` | Empty / uncited drafts refuse |
| `src/rag_citation_lab/pipeline.py` | `RagLab.ask` |
| `corpus/*.md` | Local fixture corpus (not a product policy) |
| `docs/adr-0001-refuse-when-retrieval-is-empty.md` | Why fail closed |

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Ask the fixture corpus without a server:

```bash
python -m rag_citation_lab "What is the refund window?"
python -m rag_citation_lab "What is the company's NPS?"
```

Exit `0` is an answered result with citations. Exit `1` is a refusal.
CI runs `pytest` on every push. No test calls a vendor.

## What this is not

- **Not a retrieval benchmark.** No recall, precision, or leaderboard.
- **Not a vector database.** The index is a posting list in memory.
- **Not an LLM gateway.** The default generator is extractive. Plug a
  model in if you want; the citation filter still runs.
- **Not `langgraph-production-scaffold`.** That repo is the agent
  runtime. This repo is the retrieval contract those graphs should call.
- **Not `token-cost-guard`.** That repo caps the window. This one caps
  what the window is allowed to claim.

## What I would not do

- Let the model "use general knowledge" when the index is empty. That
  is how citations become decoration.
- Publish a recall number from three markdown files.
- Treat a URL in the prose as a citation. The structured field is the
  contract; it must be a retrieved chunk id.
- Drop the refusal to raise a demo "answer rate".
- Put Pinecone in the happy path of a lab that is proving a policy.

## License

Apache-2.0. Copyright 2026 Bruno Carvalho de Aquino.
