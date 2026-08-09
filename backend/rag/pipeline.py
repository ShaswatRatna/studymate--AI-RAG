"""
The full RAG pipeline, orchestrated:

ingest_document(): Document -> loader -> splitter -> embeddings -> vectorstore
answer_question(): Question -> retriever -> generator -> grounded answer + sources

This is the only module routes/upload.py and routes/chat.py should import
from `rag/` — it hides the individual stages so routes stay thin.
"""

from dataclasses import dataclass

from rag import retriever
from rag.embeddings import EmbeddingProvider, get_embedding_provider
from rag.generator import LLMProvider, RetrievedChunk, build_prompt, get_llm_provider
from rag.loader import load_text
from rag.splitter import split_into_chunks


@dataclass
class IngestResult:
    chunk_count: int


@dataclass
class AnswerResult:
    answer: str
    sources: list[dict]


def ingest_document(
    file_path: str,
    user_id: str,
    document_id: str,
    filename: str,
    embedder: EmbeddingProvider | None = None,
) -> IngestResult:
    embedder = embedder or get_embedding_provider()
    raw_text = load_text(file_path)
    chunks = split_into_chunks(raw_text)
    count = retriever.add_chunks(user_id, document_id, filename, chunks, embedder)
    return IngestResult(chunk_count=count)


def answer_question(
    question: str,
    user_id: str,
    document_ids: list[str] | None = None,
    difficulty: str = "intermediate",
    top_k: int = 5,
    embedder: EmbeddingProvider | None = None,
    llm: LLMProvider | None = None,
) -> AnswerResult:
    embedder = embedder or get_embedding_provider()
    llm = llm or get_llm_provider()

    hits = retriever.search(user_id, question, embedder, top_k=top_k, document_ids=document_ids)
    retrieved = [
        RetrievedChunk(text=h["text"], filename=h["filename"], page=h["page"], score=h["score"])
        for h in hits
    ]

    prompt = build_prompt(question, retrieved, difficulty=difficulty)
    answer = llm.generate(prompt)

    sources = [
        {"filename": h["filename"], "page": h["page"], "score": round(h["score"], 4)}
        for h in hits
    ]
    return AnswerResult(answer=answer, sources=sources)
