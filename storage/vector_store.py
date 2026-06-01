"""Persistent vector store using FAISS with disk serialization."""

from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import faiss
import numpy as np

from config import AppConfig

logger = logging.getLogger(__name__)


class VectorStore:
    """FAISS vector store with save/load and metadata tracking."""

    def __init__(self, config: AppConfig) -> None:
        self._path = config.vector_store_path
        self._dimension = config.embedding_dimension
        self._index: Optional[faiss.IndexFlatL2] = None
        self._chunks: list[str] = []
        self._metadata: dict = {}

    @property
    def is_loaded(self) -> bool:
        return self._index is not None and len(self._chunks) > 0

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    @property
    def chunks(self) -> list[str]:
        return list(self._chunks)

    @property
    def index(self) -> Optional[faiss.IndexFlatL2]:
        return self._index

    def build(self, embeddings: np.ndarray, chunks: list[str]) -> None:
        """Build a new index from embeddings and chunks.

        Args:
            embeddings: numpy array of shape (n, dimension).
            chunks: List of text chunks.
        """
        if embeddings.shape[0] != len(chunks):
            raise ValueError(
                f"Embeddings count ({embeddings.shape[0]}) "
                f"does not match chunks count ({len(chunks)})"
            )

        self._index = faiss.IndexFlatL2(embeddings.shape[1])
        self._index.add(embeddings)
        self._chunks = list(chunks)
        self._metadata = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "chunk_count": len(chunks),
            "dimension": embeddings.shape[1],
        }

        logger.info(
            "Built vector store: %d chunks, dimension %d",
            len(chunks),
            embeddings.shape[1],
        )

    def add(self, embeddings: np.ndarray, chunks: list[str]) -> None:
        """Add new embeddings to existing index."""
        if self._index is None:
            self.build(embeddings, chunks)
            return

        self._index.add(embeddings)
        self._chunks.extend(chunks)
        self._metadata["chunk_count"] = len(self._chunks)
        self._metadata["updated_at"] = datetime.now(timezone.utc).isoformat()

    def save(self) -> None:
        """Persist index and metadata to disk."""
        if self._index is None:
            raise RuntimeError("No index to save")

        self._path.mkdir(parents=True, exist_ok=True)

        faiss.write_index(self._index, str(self._path / "index.faiss"))

        with open(self._path / "chunks.json", "w", encoding="utf-8") as f:
            json.dump(self._chunks, f, ensure_ascii=False)

        with open(self._path / "metadata.json", "w", encoding="utf-8") as f:
            json.dump(self._metadata, f, indent=2, ensure_ascii=False)

        logger.info("Saved vector store to %s", self._path)

    def load(self) -> bool:
        """Load index and metadata from disk.

        Returns:
            True if loaded successfully, False if no saved data exists.
        """
        index_path = self._path / "index.faiss"
        chunks_path = self._path / "chunks.json"

        if not index_path.exists() or not chunks_path.exists():
            logger.info("No saved vector store found at %s", self._path)
            return False

        self._index = faiss.read_index(str(index_path))

        with open(chunks_path, "r", encoding="utf-8") as f:
            self._chunks = json.load(f)

        metadata_path = self._path / "metadata.json"
        if metadata_path.exists():
            with open(metadata_path, "r", encoding="utf-8") as f:
                self._metadata = json.load(f)

        logger.info(
            "Loaded vector store: %d chunks from %s",
            len(self._chunks),
            self._path,
        )
        return True

    def clear(self) -> None:
        """Remove all data from the store."""
        self._index = None
        self._chunks = []
        self._metadata = {}

        if self._path.exists():
            shutil.rmtree(self._path)
            logger.info("Cleared vector store at %s", self._path)
