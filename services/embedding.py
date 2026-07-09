"""Embedding service with per-text embedding, model auto-detection, and rate limiting."""

from __future__ import annotations

import logging
import time
import random
from typing import Optional

import google.generativeai as genai
import numpy as np

from config import AppConfig

logger = logging.getLogger(__name__)

# Only models confirmed available via list_models() embedContent method
EMBEDDING_MODEL_CANDIDATES = [
    "models/gemini-embedding-2",
    "models/gemini-embedding-001",
    "models/embedding-001",
]

# Rate limiting config
_MAX_RETRIES = 5
_BASE_BACKOFF_S = 1.0   # initial wait seconds
_MAX_BACKOFF_S = 64.0   # cap
_BATCH_DELAY_S = 0.1    # between successful calls to stay under QPM limit


def _is_rate_limit_error(error: Exception) -> bool:
    msg = str(error).lower()
    return (
        "429" in msg
        or "quota" in msg
        or "resource_exhausted" in msg
        or "rate limit" in msg
        or "too many requests" in msg
    )


def _is_model_error(error: Exception) -> bool:
    msg = str(error).lower()
    return (
        "not found" in msg
        or "not supported for embedcontent" in msg
        or "unsupported" in msg
    )


def _backoff_wait(attempt: int, jitter: bool = True) -> float:
    """Exponential backoff with optional jitter. Returns actual sleep time."""
    wait = min(_BASE_BACKOFF_S * (2 ** attempt), _MAX_BACKOFF_S)
    if jitter:
        wait *= (0.5 + random.random() * 0.5)
    logger.info("Rate limit backoff: sleeping %.1fs (attempt %d)", wait, attempt + 1)
    time.sleep(wait)
    return wait


class EmbeddingService:
    """Handles text embedding via Gemini API with retries, backoff, and rate limiting."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        genai.configure(api_key=config.google_api_key)
        self._model = self._resolve_model(config.embedding_model)
        logger.info("EmbeddingService using model: %s", self._model)

    # ------------------------------------------------------------------
    # Model resolution
    # ------------------------------------------------------------------

    def _resolve_model(self, preferred: str) -> str:
        """Find a working embedding model by probing each candidate."""
        candidates = [preferred] + [
            m for m in EMBEDDING_MODEL_CANDIDATES if m != preferred
        ]

        available = self._list_supported_models()
        if available:
            # Prioritise candidates that appear in the available list,
            # then append any available models not already in candidates.
            ordered: list[str] = [m for m in candidates if m in available]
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
            except Exception as exc:
                logger.debug("Model %s unavailable: %s", model_name, str(exc)[:100])

        logger.warning("No working model confirmed; defaulting to: %s", preferred)
        return preferred

    def _list_supported_models(self) -> list[str]:
        """Return models that support embedContent."""
        try:
            models = genai.list_models()
        except Exception as exc:
            logger.warning("Failed to list models: %s", str(exc)[:120])
            return []

        return [
            m.name
            for m in models
            if "embedContent" in (getattr(m, "supported_generation_methods", None) or [])
        ]

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def embed_texts(
        self,
        texts: list[str],
        task_type: str = "retrieval_document",
        progress_callback=None,
    ) -> np.ndarray:
        """Embed a list of texts with rate-limit-aware batching.

        Args:
            texts: List of strings to embed.
            task_type: Gemini task type string.
            progress_callback: Optional callable(current, total) for UI feedback.

        Returns:
            float32 numpy array of shape (len(texts), embedding_dim).
        """
        if not texts:
            raise ValueError("Cannot embed empty text list")

        embeddings: list[list[float]] = []
        total = len(texts)

        for i, text in enumerate(texts):
            emb = self._embed_single(text, task_type)
            embeddings.append(emb)

            if progress_callback:
                progress_callback(i + 1, total)

            # Small delay between calls to respect QPM limits
            if i < total - 1:
                time.sleep(_BATCH_DELAY_S)

        return np.array(embeddings, dtype="float32")

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a single query string."""
        result = self._embed_single(query, task_type="retrieval_query")
        return np.array(result, dtype="float32")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _embed_single(self, text: str, task_type: str) -> list[float]:
        """Embed one text with exponential-backoff retry for rate limits."""
        last_error: Optional[Exception] = None

        for attempt in range(_MAX_RETRIES):
            try:
                result = genai.embed_content(
                    model=self._model,
                    content=text,
                    task_type=task_type,
                )
                return result["embedding"]

            except Exception as exc:
                last_error = exc

                # --- Rate limit: back off and retry ---
                if _is_rate_limit_error(exc):
                    if attempt < _MAX_RETRIES - 1:
                        _backoff_wait(attempt)
                        continue
                    else:
                        logger.error(
                            "Rate limit persists after %d retries", _MAX_RETRIES
                        )
                        raise RuntimeError(
                            f"Embedding rate-limited after {_MAX_RETRIES} attempts. "
                            "Try again in a few minutes."
                        ) from exc

                # --- Bad model: re-resolve once, then retry ---
                if attempt == 0 and _is_model_error(exc):
                    refreshed = self._resolve_model(self._config.embedding_model)
                    if refreshed != self._model:
                        logger.info(
                            "Model switched: %s -> %s", self._model, refreshed
                        )
                        self._model = refreshed
                        continue  # retry immediately with new model

                # --- Other transient error: short backoff ---
                logger.warning(
                    "Embedding attempt %d/%d failed: %s",
                    attempt + 1,
                    _MAX_RETRIES,
                    str(exc)[:120],
                )
                if attempt < _MAX_RETRIES - 1:
                    time.sleep(_BASE_BACKOFF_S * (attempt + 1))

        raise RuntimeError(
            f"Embedding failed after {_MAX_RETRIES} attempts: {last_error}"
        ) from last_error
