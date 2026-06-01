"""Retrieval service with vector search and reranking."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

import numpy as np

from config import AppConfig

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """A single retrieval result with metadata."""

    text: str
    score: float
    index: int


class RetrievalService:
    """Handles vector similarity search and reranking."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config

    def search(
        self,
        query_embedding: np.ndarray,
        vector_index: object,
        chunks: list[str],
        top_k: Optional[int] = None,
    ) -> list[SearchResult]:
        """Search the vector index for similar chunks.

        Args:
            query_embedding: The query vector.
            vector_index: FAISS index to search.
            chunks: List of text chunks.
            top_k: Number of results to return.

        Returns:
            List of SearchResult objects sorted by relevance.
        """
        k = top_k or self._config.retrieval_top_k
        k = min(k, len(chunks))

        distances, indices = vector_index.search(
            query_embedding.reshape(1, -1), k
        )

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(chunks):
                continue
            score = float(1.0 / (1.0 + dist))
            results.append(
                SearchResult(text=chunks[idx], score=score, index=int(idx))
            )

        return results

    def rerank(
        self,
        results: list[SearchResult],
        top_k: Optional[int] = None,
    ) -> list[SearchResult]:
        """Rerank results by score and return top-k.

        Args:
            results: Initial search results.
            top_k: Number of results to keep after reranking.

        Returns:
            Reranked results list.
        """
        k = top_k or self._config.rerank_top_k
        sorted_results = sorted(results, key=lambda r: r.score, reverse=True)
        return sorted_results[:k]

    def build_context(self, results: list[SearchResult]) -> str:
        """Combine search results into a context string.

        Args:
            results: Ranked search results.

        Returns:
            Combined context with separators.
        """
        return "\n\n---\n\n".join(r.text for r in results)
