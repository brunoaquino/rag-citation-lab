# ADR 0001 — Refuse when retrieval is empty

- Status: accepted
- Date: 2026-08-24
- Author: Bruno Carvalho de Aquino

## Context

A RAG demo that always answers trains the wrong habit. The model fills
gaps with fluency. Operators then publish recall, precision, or "grounded
rate" numbers that were never measured on a labeled set.

The useful contract is smaller: if the index returns nothing, the system
must not answer. If it answers, every claim must point at a chunk id that
was actually retrieved.

## Decision

1. Chunk local markdown into stable ids (`{source}:{nnn}`).
2. Retrieve with an in-memory lexical index. No paid vector database.
3. Empty retrieval is a **refusal**, not a softer prompt.
4. A draft that cites no retrieved id is also a refusal. Invented ids
   are dropped before the answer is accepted.
5. Tests encode those two rules. This repository does not publish
   recall, precision, or any other retrieval score.

The default generator is extractive. A model can replace it. The
answerer still filters citations. The model is not the policy.

## Consequences

- Questions outside the corpus fail closed. That is the product.
- A lexical miss is a miss. Embeddings might have retrieved a neighbor.
  This lab does not claim they would have, and does not invent a lift.
- Citation ids are an address into the index, not a footnote style.
  Changing chunk order changes the address. That is acceptable: the
  id is versioned with the file.
- Pinecone, Weaviate, or a vendor embedding API would add cost and a
  second failure mode. They are out of scope until a measured need
  appears.
