"""
Vector storage + retrieval stage.

One FAISS index per user (not per document) so a question can pull context
across every document that user has uploaded. Each index is backed by two
files on disk: a `.faiss` index and a `.meta.json` sidecar holding the
chunk text/page/document_id for each vector — FAISS itself only stores
vectors, not payloads, so the sidecar is what makes citations possible.

This module has zero network dependency — faiss-cpu runs entirely
locally, which is why we can genuinely test it here.
"""

import json
from pathlib import Path

import faiss
import numpy as np

from config import settings
from rag.embeddings import EmbeddingProvider
from rag.splitter import Chunk


def _index_paths(user_id: str) -> tuple[Path, Path]:
    base = Path(settings.vector_store_path)
    base.mkdir(parents=True, exist_ok=True)
    return base / f"{user_id}.faiss", base / f"{user_id}.meta.json"


def _load_meta(meta_path: Path) -> list[dict]:
    if meta_path.exists():
        return json.loads(meta_path.read_text())
    return []


def add_chunks(
    user_id: str,
    document_id: str,
    filename: str,
    chunks: list[Chunk],
    embedder: EmbeddingProvider,
) -> int:
    """Embeds and appends chunks to the user's index. Returns count added."""
    if not chunks:
        return 0

    index_path, meta_path = _index_paths(user_id)
    vectors = np.array(embedder.embed_documents([c.text for c in chunks]), dtype=np.float32)
    faiss.normalize_L2(vectors)  # so inner product == cosine similarity

    if index_path.exists():
        index = faiss.read_index(str(index_path))
    else:
        index = faiss.IndexFlatIP(embedder.dimension)

    index.add(vectors)
    faiss.write_index(index, str(index_path))

    meta = _load_meta(meta_path)
    for chunk in chunks:
        meta.append(
            {
                "document_id": document_id,
                "filename": filename,
                "page": chunk.page,
                "text": chunk.text,
            }
        )
    meta_path.write_text(json.dumps(meta))
    return len(chunks)


def search(
    user_id: str,
    query: str,
    embedder: EmbeddingProvider,
    top_k: int = 5,
    document_ids: list[str] | None = None,
) -> list[dict]:
    """Returns the top_k most relevant chunks with their source metadata,
    each annotated with a similarity score. Optionally restricted to a
    subset of document_ids (e.g. "only search Unit 3 notes")."""
    index_path, meta_path = _index_paths(user_id)
    if not index_path.exists():
        return []

    index = faiss.read_index(str(index_path))
    meta = _load_meta(meta_path)
    if index.ntotal == 0 or not meta:
        return []

    query_vector = np.array([embedder.embed_query(query)], dtype=np.float32)
    faiss.normalize_L2(query_vector)

    # Over-fetch when filtering by document_ids, since some hits may be
    # filtered out afterward.
    search_k = min(index.ntotal, top_k * 5 if document_ids else top_k)
    scores, indices = index.search(query_vector, search_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1 or idx >= len(meta):
            continue
        entry = meta[idx]
        if document_ids is not None and entry["document_id"] not in document_ids:
            continue
        results.append({**entry, "score": float(score)})
        if len(results) >= top_k:
            break

    return results
