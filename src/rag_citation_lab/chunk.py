from __future__ import annotations

import re
from pathlib import Path

from rag_citation_lab.models import Chunk

_HEADING = re.compile(r"(?m)^#{1,6} .+$")


def source_prefix(source: str) -> str:
    stem = source.rsplit(".", 1)[0]
    return stem.replace("/", "-").replace("\\", "-")


def chunk_markdown(source: str, text: str, *, max_chars: int = 800) -> tuple[Chunk, ...]:
    """Split a markdown document into headed sections, then by size.

    Ids are `{source-stem}:{n:03d}` in document order. They stay stable
    while the file order stays stable. That is the citation address.
    """
    prefix = source_prefix(source)
    sections = _headed_sections(text)
    pieces: list[str] = []
    for section in sections:
        pieces.extend(_split_oversized(section, max_chars=max_chars))
    chunks: list[Chunk] = []
    for index, piece in enumerate(pieces, start=1):
        chunks.append(Chunk(id=f"{prefix}:{index:03d}", source=source, text=piece))
    return tuple(chunks)


def load_markdown_dir(root: Path) -> tuple[Chunk, ...]:
    """Load every `*.md` under `root` in path order."""
    if not root.is_dir():
        raise FileNotFoundError(f"corpus directory not found: {root}")
    chunks: list[Chunk] = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        chunks.extend(chunk_markdown(rel, path.read_text(encoding="utf-8")))
    return tuple(chunks)


def _headed_sections(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n").strip()
    if not normalized:
        return []
    matches = list(_HEADING.finditer(normalized))
    if not matches:
        body = normalized.strip()
        return [body] if body else []
    sections: list[str] = []
    preamble = normalized[: matches[0].start()].strip()
    if preamble:
        sections.append(preamble)
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(normalized)
        block = normalized[match.start() : end].strip()
        if block:
            sections.append(block)
    return sections


def _split_oversized(section: str, *, max_chars: int) -> list[str]:
    if len(section) <= max_chars:
        return [section]
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", section) if part.strip()]
    if len(paragraphs) <= 1:
        return [section]
    packed: list[str] = []
    current = ""
    for paragraph in paragraphs:
        candidate = paragraph if not current else f"{current}\n\n{paragraph}"
        if current and len(candidate) > max_chars:
            packed.append(current)
            current = paragraph
            continue
        current = candidate
    if current:
        packed.append(current)
    return packed
