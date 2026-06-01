"""Embedding service with per-text embedding and model auto-detection."""

from __future__ import annotations

import logging
from typing import Optional

import google.generativeai as genai
import numpy as np

from config import AppConfig

logger = logging.getLogger(__name__)

EMBEDDING_MODEL_CANDIDATES = [
    "models/text-embedding-005",
    "models/gemini-embedding-001",
    "models/embedding-001",
    "gemini-embedding-004",
]


class EmbeddingService:
    """Handles text embedding via Gemini API with per-call embedding."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        genai.configure(api_key=config.google_api_key)
        self._model = self._resolve_model(config.embedding_model)
        logger.info("EmbeddingService using model: %s", self._model)

    def _resolve_model(self, preferred: str) -> str:
        """Find a working embedding model by trying each candidate."""
        candidates = [preferred] + [
            m for m in EMBEDDING_MODEL_CANDIDATES if m != preferred
        ]
        available = self._list_supported_models()
        if available:
            ordered = [m for m in candidates if m in available]
            ordered.extend([m for m in available if m not in ordered])
        else:
            ordered = candidates

        for model_name in ordered:
            try:
                genai.embed_content(
                    model=model_name,
                    content="test",
                    task_type="retrieval_document",
                )
                logger.info("Resolved embedding model: %s", model_name)
                return model_name
            except Exception as e:
                logger.debug(
                    "Model %s unavailable: %s", model_name, str(e)[:80]
                )

        logger.warning(
            "No working model found, using config default: %s", preferred
        )
        return preferred

    def _list_supported_models(self) -> list[str]:
        """Return models that support embedContent, if available."""
        try:
            models = genai.list_models()
        except Exception as e:
            logger.warning(
                "Failed to list models for embedding: %s", str(e)[:120]
            )
            return []

        supported = []
        for model in models:
            methods = getattr(model, "supported_generation_methods", None) or []
            if "embedContent" in methods:
                supported.append(model.name)

        return supported

    def embed_texts(
        self,
        texts: list[str],
        task_type: str = "retrieval_document",
    ) -> np.ndarray:
        """Embed a list of texts one at a time.

        The Gemini embed_content API processes one string per call
        when the content parameter is a plain string.
        """
        if not texts:
            raise ValueError("Cannot embed empty text list")

        embeddings = []
        for text in texts:
            emb = self._embed_single(text, task_type)
            embeddings.append(emb)

        return np.array(embeddings).astype("float32")

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a single query string."""
        result = self._embed_single(query, task_type="retrieval_query")
        return np.array(result, dtype="float32")

    def _embed_single(
        self, text: str, task_type: str
    ) -> list[float]:
        """Embed a single text with retry logic."""
        max_retries = 3
        last_error: Optional[Exception] = None

        for attempt in range(max_retries):
            try:
                result = genai.embed_content(
                    model=self._model,
                    content=text,
                    task_type=task_type,
                )
                return result["embedding"]
            except Exception as e:
                last_error = e
                if attempt == 0 and self._is_model_error(e):
                    refreshed = self._resolve_model(self._config.embedding_model)
                    if refreshed != self._model:
                        logger.info(
                            "Embedding model updated: %s -> %s",
                            self._model,
                            refreshed,
                        )
                        self._model = refreshed
                        continue
                logger.warning(
                    "Embedding attempt %d/%d failed: %s",
                    attempt + 1,
                    max_retries,
                    str(e)[:120],
                )

        raise RuntimeError(
            f"Embedding failed after {max_retries} attempts: {last_error}"
        )

    @staticmethod
    def _is_model_error(error: Exception) -> bool:
        message = str(error).lower()
        return (
            "not found" in message
            or "not supported for embedcontent" in message
            or "unsupported" in message
        )
