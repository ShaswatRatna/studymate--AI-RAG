"""
Advanced AI study features — all reuse the same retriever + LLMProvider as
the core chat pipeline, just with different prompts. No new infrastructure
needed, which is the point of separating stages in rag/ from day one.
"""

from dataclasses import dataclass

from rag import retriever
from rag.embeddings import EmbeddingProvider, get_embedding_provider
from rag.generator import LLMProvider, get_llm_provider


def _gather_context(user_id: str, document_ids: list[str], embedder: EmbeddingProvider, topic: str = "") -> str:
    """Pulls the most relevant chunks for the given document(s)/topic and
    joins them into a single context blob for summary/quiz/flashcard prompts."""
    query = topic or "key concepts, definitions, and important topics"
    hits = retriever.search(user_id, query, embedder, top_k=12, document_ids=document_ids)
    return "\n\n".join(f"[{h['filename']}, Page {h['page']}]\n{h['text']}" for h in hits) or "(no content found)"


@dataclass
class StudyToolResult:
    content: str


def summarize(
    user_id: str,
    document_ids: list[str],
    topic: str = "",
    embedder: EmbeddingProvider | None = None,
    llm: LLMProvider | None = None,
) -> StudyToolResult:
    embedder = embedder or get_embedding_provider()
    llm = llm or get_llm_provider()
    context = _gather_context(user_id, document_ids, embedder, topic)

    prompt = (
        "You are StudyMate AI. Summarize the following study material for exam "
        "revision. Produce three sections: 'Important Topics', 'Key Points' "
        "(bullet list), and 'Exam-Focused Notes'. Use ONLY the given context.\n\n"
        f"CONTEXT:\n{context}\n\nANSWER:"
    )
    return StudyToolResult(content=llm.generate(prompt))


def generate_quiz(
    user_id: str,
    document_ids: list[str],
    topic: str = "",
    num_questions: int = 10,
    question_types: str = "MCQ, short answer, and long answer",
    embedder: EmbeddingProvider | None = None,
    llm: LLMProvider | None = None,
) -> StudyToolResult:
    embedder = embedder or get_embedding_provider()
    llm = llm or get_llm_provider()
    context = _gather_context(user_id, document_ids, embedder, topic)

    prompt = (
        f"You are StudyMate AI. Using ONLY the context below, generate "
        f"{num_questions} exam-style questions covering a mix of {question_types}. "
        "For MCQs, include 4 options and mark the correct one. Number every question.\n\n"
        f"CONTEXT:\n{context}\n\nANSWER:"
    )
    return StudyToolResult(content=llm.generate(prompt))


def generate_flashcards(
    user_id: str,
    document_ids: list[str],
    topic: str = "",
    num_cards: int = 10,
    embedder: EmbeddingProvider | None = None,
    llm: LLMProvider | None = None,
) -> StudyToolResult:
    embedder = embedder or get_embedding_provider()
    llm = llm or get_llm_provider()
    context = _gather_context(user_id, document_ids, embedder, topic)

    prompt = (
        f"You are StudyMate AI. Using ONLY the context below, generate {num_cards} "
        "flashcards as a numbered list, each formatted exactly as:\n"
        "Q: <question>\nA: <answer>\n\n"
        f"CONTEXT:\n{context}\n\nANSWER:"
    )
    return StudyToolResult(content=llm.generate(prompt))
