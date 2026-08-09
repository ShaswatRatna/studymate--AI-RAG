"""
Cleaning + chunking stage:
Loader output -> [splitter.py] -> list[Chunk] -> embeddings.py

Chunks carry page metadata so the generator can cite "Page 32" instead of
just a filename — this is what makes the citation feature in the RAG
answer possible, not a decoration added afterward.
"""

import re
from dataclasses import dataclass, field

from langchain_text_splitters import RecursiveCharacterTextSplitter

_PAGE_MARKER = re.compile(r"\[\[page:(\d+)\]\]")


@dataclass
class Chunk:
    text: str
    page: int | None = None
    metadata: dict = field(default_factory=dict)


def clean_text(raw_text: str) -> str:
    """Collapse excess whitespace without touching page markers."""
    text = re.sub(r"[ \t]+", " ", raw_text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_chunks(
    raw_text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 120,
) -> list[Chunk]:
    """
    Splits page-by-page first (so a chunk never silently spans a page
    boundary without knowing it), then applies recursive character
    splitting within each page for chunks that are still too long.
    """
    cleaned = clean_text(raw_text)

    # Split on page markers left by loader.py's PDF path. Plain text/docx
    # files have no markers, so this yields a single "page" of None.
    parts = _PAGE_MARKER.split(cleaned)
    chunks: list[Chunk] = []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    if len(parts) == 1:
        # No page markers found.
        for piece in splitter.split_text(parts[0]):
            piece = piece.strip()
            if piece:
                chunks.append(Chunk(text=piece, page=None))
        return chunks

    # re.split with a capturing group yields: [pre, page_num, page_text, page_num, page_text, ...]
    it = iter(parts[1:])
    for page_num_str, page_text in zip(it, it):
        page_num = int(page_num_str)
        for piece in splitter.split_text(page_text):
            piece = piece.strip()
            if piece:
                chunks.append(Chunk(text=piece, page=page_num))

    return chunks
