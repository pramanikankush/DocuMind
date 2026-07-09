"""Configuration management with validation and defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    """Application configuration loaded from environment variables."""

    google_api_key: str
    gemini_model: str = "gemini-2.5-flash"
    embedding_model: str = "models/gemini-embedding-001"
    embedding_dimension: int = 3072

    chunk_size: int = 800
    chunk_overlap: int = 100
    retrieval_top_k: int = 5
    rerank_top_k: int = 3

    max_upload_size_mb: int = 50
    max_pages_per_pdf: int = 500
    session_ttl_hours: int = 24

    vector_store_path: Path = field(default_factory=lambda: Path("data/vectors"))
    log_level: str = "INFO"

    @classmethod
    def from_env(cls, env_path: Optional[Path] = None) -> "AppConfig":
        """Load configuration from environment variables or Streamlit secrets."""
        if env_path and env_path.exists():
            load_dotenv(env_path)
        else:
            load_dotenv(Path(__file__).parent / ".env")

        # Try st.secrets first (Streamlit Cloud), then fall back to os.environ
        def _get(key: str, default: str = "") -> str:
            try:
                import streamlit as st  # noqa: PLC0415
                val = st.secrets.get(key, "")
                if val:
                    return str(val)
            except Exception:
                pass
            return os.getenv(key, default)

        api_key = _get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY not set. "
                "Add it to .env (local) or Streamlit Cloud secrets (deployed)."
            )

        return cls(
            google_api_key=api_key,
            gemini_model=_get("GEMINI_MODEL", "gemini-2.5-flash"),
            embedding_model=_get("EMBEDDING_MODEL", "models/gemini-embedding-001"),
            embedding_dimension=int(_get("EMBEDDING_DIMENSION", "3072")),
            chunk_size=int(_get("CHUNK_SIZE", "800")),
            chunk_overlap=int(_get("CHUNK_OVERLAP", "100")),
            retrieval_top_k=int(_get("RETRIEVAL_TOP_K", "5")),
            rerank_top_k=int(_get("RERANK_TOP_K", "3")),
            max_upload_size_mb=int(_get("MAX_UPLOAD_SIZE_MB", "50")),
            max_pages_per_pdf=int(_get("MAX_PAGES_PER_PDF", "500")),
            session_ttl_hours=int(_get("SESSION_TTL_HOURS", "24")),
            vector_store_path=Path(_get("VECTOR_STORE_PATH", "data/vectors")),
            log_level=_get("LOG_LEVEL", "INFO"),
        )

    def validate(self) -> list[str]:
        """Return list of validation errors (empty if valid)."""
        errors = []
        if not self.google_api_key:
            errors.append("GOOGLE_API_KEY is required")
        if self.chunk_size < 100:
            errors.append("CHUNK_SIZE must be >= 100")
        if self.retrieval_top_k < 1:
            errors.append("RETRIEVAL_TOP_K must be >= 1")
        if self.rerank_top_k > self.retrieval_top_k:
            errors.append("RERANK_TOP_K cannot exceed RETRIEVAL_TOP_K")
        return errors
