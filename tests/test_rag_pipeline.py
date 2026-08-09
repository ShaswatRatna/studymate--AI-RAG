"""
Tests the RAG pipeline building blocks directly (no HTTP layer), using a
REAL PDF (via reportlab), REAL pypdf/python-docx extraction, REAL FAISS
index read/write, and the deterministic embedding provider (no network).
This proves the mechanics of the pipeline work, independent of any LLM API.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from rag.embeddings import DeterministicEmbeddingProvider
from rag.loader import UnsupportedFileTypeError, load_text
from rag.splitter import split_into_chunks
from rag import retriever


def test_load_text_extracts_real_pdf_content(sample_pdf_path):
    text = load_text(sample_pdf_path)
    assert "Deadlock prevention" in text
    assert "Paging" in text
    assert "[[page:1]]" in text
    assert "[[page:2]]" in text


def test_load_text_extracts_txt_content(sample_txt_path):
    text = load_text(sample_txt_path)
    assert "Normalization in DBMS" in text


def test_load_text_rejects_unsupported_extension(tmp_path):
    bad_file = tmp_path / "notes.xyz"
    bad_file.write_text("irrelevant")
    try:
        load_text(bad_file)
        assert False, "expected UnsupportedFileTypeError"
    except UnsupportedFileTypeError:
        pass


def test_split_into_chunks_preserves_page_numbers(sample_pdf_path):
    text = load_text(sample_pdf_path)
    chunks = split_into_chunks(text, chunk_size=500, chunk_overlap=50)
    assert len(chunks) >= 2
    pages = {c.page for c in chunks}
    assert pages == {1, 2}
    assert any("Deadlock" in c.text for c in chunks if c.page == 1)
    assert any("Paging" in c.text for c in chunks if c.page == 2)


def test_split_into_chunks_without_page_markers(sample_txt_path):
    text = load_text(sample_txt_path)
    chunks = split_into_chunks(text)
    assert len(chunks) >= 1
    assert all(c.page is None for c in chunks)


def test_deterministic_embedding_is_stable_and_correct_dimension():
    embedder = DeterministicEmbeddingProvider(dimension=384)
    vec1 = embedder.embed_query("deadlock prevention")
    vec2 = embedder.embed_query("deadlock prevention")
    assert vec1 == vec2
    assert len(vec1) == 384


def test_similar_text_embeds_closer_than_unrelated_text():
    import numpy as np

    embedder = DeterministicEmbeddingProvider(dimension=384)
    a = np.array(embedder.embed_query("deadlock prevention operating systems"))
    b = np.array(embedder.embed_query("deadlock avoidance operating systems"))
    c = np.array(embedder.embed_query("cooking pasta recipe"))
    sim_ab = float(a @ b)
    sim_ac = float(a @ c)
    assert sim_ab > sim_ac


def test_faiss_add_and_search_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("VECTOR_STORE_PATH", str(tmp_path))
    from config import get_settings
    get_settings.cache_clear()
    import config
    monkeypatch.setattr(config.settings, "vector_store_path", str(tmp_path))

    embedder = DeterministicEmbeddingProvider(dimension=64)
    chunks = split_into_chunks(
        "Deadlock prevention removes one of the four necessary conditions. "
        "Paging avoids external fragmentation in memory management."
    )
    added = retriever.add_chunks("user123", "doc1", "os_notes.pdf", chunks, embedder)
    assert added == len(chunks)

    results = retriever.search("user123", "how to prevent deadlock", embedder, top_k=2)
    assert len(results) >= 1
    assert results[0]["document_id"] == "doc1"
    assert results[0]["filename"] == "os_notes.pdf"


def test_faiss_search_with_no_index_returns_empty(tmp_path, monkeypatch):
    import config
    monkeypatch.setattr(config.settings, "vector_store_path", str(tmp_path / "empty"))
    embedder = DeterministicEmbeddingProvider(dimension=64)
    results = retriever.search("nobody", "anything", embedder)
    assert results == []
