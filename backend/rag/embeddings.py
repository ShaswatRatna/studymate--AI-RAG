"""
Embedding stage: Chunk text -> vector.

Two providers behind one interface:
- HuggingFaceEmbeddingProvider — real sentence-transformers model, used in
  production. Requires network access to download the model on first run.
- DeterministicEmbeddingProvider — no network, no model weights, used for
  local dev/tests/CI so the pipeline is fully exercisable without
  internet access. It hashes text into a fixed-size vector: not
  semantically meaningful, but stable and dimensionally correct, so
  retriever.py and the FAISS index can be tested end-to-end offline.

Select which one loads via config.settings — swap by changing one env var,
nothing else in the pipeline changes.
"""

import hashlib
from abc import ABC, abstractmethod

import numpy as np


class EmbeddingProvider(ABC):
    dimension: int

    @abstractmethod
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        ...

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        ...


class HuggingFaceEmbeddingProvider(EmbeddingProvider):
    """Wraps sentence-transformers. Downloads the model on first use —
    needs network access to huggingface.co, which is why this isn't the
    default in offline/test environments."""

    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer  # imported lazily

        self._model = SentenceTransformer(model_name)
        self.dimension = self._model.get_sentence_embedding_dimension()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._model.encode(texts, convert_to_numpy=True).tolist()

    def embed_query(self, text: str) -> list[float]:
        return self._model.encode([text], convert_to_numpy=True)[0].tolist()


class DeterministicEmbeddingProvider(EmbeddingProvider):
    """Offline, dependency-free stand-in with the same interface. Same text
    always produces the same vector, and textually similar strings land
    closer together than unrelated ones (via shared word hashing), which
    is enough for the retrieval logic itself to be meaningfully tested
    without a real model."""

    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    def _embed_one(self, text: str) -> list[float]:
        vector = np.zeros(self.dimension, dtype=np.float32)
        words = text.lower().split()
        if not words:
            return vector.tolist()
        for word in words:
            digest = hashlib.sha256(word.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[idx] += sign
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed_one(text)


_provider_instance: EmbeddingProvider | None = None


def get_embedding_provider() -> EmbeddingProvider:
    """Cached singleton so the model (if real) loads once per process."""
    global _provider_instance
    if _provider_instance is not None:
        return _provider_instance

    from config import settings

    if settings.environment == "test" or settings.embedding_model_name == "deterministic":
        _provider_instance = DeterministicEmbeddingProvider()
    else:
        _provider_instance = HuggingFaceEmbeddingProvider(settings.embedding_model_name)
    return _provider_instance


def set_embedding_provider(provider: EmbeddingProvider) -> None:
    """Test hook — lets tests force the deterministic provider explicitly."""
    global _provider_instance
    _provider_instance = provider
