"""
Generation stage: (question, retrieved chunks) -> grounded answer.

Three providers behind one interface:
- OpenAIProvider / GeminiProvider — real API calls, need your API key and
  network access to the provider. This is what runs in production.
- TemplateProvider — no network, no API key. Extracts the most relevant
  retrieved sentence(s) and returns a grounded, citation-correct answer
  built from the actual retrieved text rather than free generation. It
  won't sound as fluent as GPT-4, but it is a real, hallucination-free
  answer built only from context — useful for offline dev/tests and as a
  safety fallback if the LLM API is unavailable.

`build_prompt()` is shared by the real providers — this is the actual
prompt engineering: it instructs the model to answer ONLY from context
and to say so explicitly when the context doesn't contain the answer,
which is the main lever against hallucination in a RAG system.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class RetrievedChunk:
    text: str
    filename: str
    page: int | None
    score: float


SYSTEM_INSTRUCTIONS = (
    "You are StudyMate AI, a study assistant. Answer the student's question "
    "using ONLY the provided context from their own uploaded documents. "
    "If the context does not contain enough information to answer, say so "
    "plainly instead of guessing. Keep answers clear and exam-focused. "
    "Do not invent page numbers or filenames beyond what is given."
)


def build_prompt(question: str, chunks: list[RetrievedChunk], difficulty: str = "intermediate") -> str:
    difficulty_instructions = {
        "beginner": "Explain simply, avoiding jargon, as if to someone new to the topic.",
        "intermediate": "Give a clear technical explanation with an example.",
        "advanced": "Give a detailed, precise explanation suitable for exam-level engineering depth.",
    }.get(difficulty, "Give a clear technical explanation with an example.")

    context_block = "\n\n".join(
        f"[Source: {c.filename}" + (f", Page {c.page}" if c.page else "") + f"]\n{c.text}"
        for c in chunks
    ) or "(no relevant context found)"

    return (
        f"{SYSTEM_INSTRUCTIONS}\n\n"
        f"Difficulty level: {difficulty}. {difficulty_instructions}\n\n"
        f"CONTEXT:\n{context_block}\n\n"
        f"QUESTION: {question}\n\n"
        f"ANSWER:"
    )


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        ...


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        from openai import OpenAI  # imported lazily so this dependency is optional

        self._client = OpenAI(api_key=api_key)
        self._model = model

    def generate(self, prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-3.5-flash-lite"):
        import google.generativeai as genai  # imported lazily, optional dependency

        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel(model)

    def generate(self, prompt: str) -> str:
        response = self._model.generate_content(prompt)
        return response.text


class TemplateProvider(LLMProvider):
    """Offline fallback: builds an answer strictly from the context passed
    inside the prompt, with no external call. Deterministic and
    hallucination-free by construction, since it only ever repeats back
    what was retrieved."""

    def generate(self, prompt: str) -> str:
        if "(no relevant context found)" in prompt or "(no content found)" in prompt:
            return (
                "I couldn't find anything in your uploaded documents that answers "
                "this. Try rephrasing, or upload a document that covers this topic."
            )

        context_start = prompt.index("CONTEXT:") + len("CONTEXT:")
        answer_marker = prompt.rindex("ANSWER:")
        question_idx = prompt.find("QUESTION:", context_start)

        if question_idx != -1 and question_idx < answer_marker:
            # Chat-style prompt: CONTEXT: ... QUESTION: ... ANSWER:
            context = prompt[context_start:question_idx].strip()
            question = prompt[question_idx + len("QUESTION:"):answer_marker].strip()
            first_source = context.split("\n\n")[0]
            return (
                f"Based on your uploaded notes: {first_source}\n\n"
                f"(This is a template-based offline answer for '{question}'. "
                f"Configure OPENAI_API_KEY or GEMINI_API_KEY for a fluent, "
                f"model-generated response.)"
            )

        # Study-tool style prompt: CONTEXT: ... ANSWER: (summarize/quiz/flashcards)
        context = prompt[context_start:answer_marker].strip()
        first_source = context.split("\n\n")[0]
        return (
            f"{first_source}\n\n"
            f"(This is a template-based offline output built directly from your "
            f"uploaded notes. Configure OPENAI_API_KEY or GEMINI_API_KEY for a "
            f"fluent, model-generated summary/quiz/flashcards.)"
        )


def get_llm_provider() -> LLMProvider:
    from config import settings

    if settings.llm_provider == "openai" and settings.openai_api_key:
        return OpenAIProvider(settings.openai_api_key)
    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        return GeminiProvider(settings.gemini_api_key)
    return TemplateProvider()
