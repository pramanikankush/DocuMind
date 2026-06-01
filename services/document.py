"""Document processing service for PDF extraction and chunking."""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass
from typing import BinaryIO

import PyPDF2

from config import AppConfig

logger = logging.getLogger(__name__)


@dataclass
class ProcessedDocument:
    """Result of document processing."""

    filename: str
    chunks: list[str]
    total_pages: int
    total_chars: int


class DocumentService:
    """Handles PDF extraction and intelligent chunking."""

    def __init__(self, config: AppConfig) -> None:
        self._chunk_size = config.chunk_size
        self._chunk_overlap = config.chunk_overlap
        self._max_pages = config.max_pages_per_pdf

    def process_pdf(self, file: BinaryIO, filename: str) -> ProcessedDocument:
        """Extract text from PDF and split into chunks.

        Args:
            file: Binary file object.
            filename: Name of the PDF file.

        Returns:
            ProcessedDocument with chunks and metadata.

        Raises:
            ValueError: If PDF is invalid or too large.
        """
        text = self._extract_text(file)
        chunks = self._chunk_text(text)

        logger.info(
            "Processed %s: %d pages, %d chars, %d chunks",
            filename,
            self._total_pages,
            len(text),
            len(chunks),
        )

        return ProcessedDocument(
            filename=filename,
            chunks=chunks,
            total_pages=self._total_pages,
            total_chars=len(text),
        )

    def _extract_text(self, file: BinaryIO) -> str:
        """Extract text from a PDF file."""
        try:
            reader = PyPDF2.PdfReader(file)
        except Exception as e:
            raise ValueError(f"Invalid PDF file: {e}") from e

        self._total_pages = len(reader.pages)

        if self._total_pages > self._max_pages:
            raise ValueError(
                f"PDF has {self._total_pages} pages, "
                f"exceeds limit of {self._max_pages}"
            )

        text_parts = []
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text.strip())
            else:
                logger.warning("Page %d returned empty text", i + 1)

        return "\n\n".join(text_parts)

    def _chunk_text(self, text: str) -> list[str]:
        """Split text into overlapping chunks.

        Uses sentence-boundary awareness when possible to avoid
        breaking mid-sentence.
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + self._chunk_size

            if end < text_len:
                for sep in ["\n\n", "\n", ". ", "! ", "? ", " "]:
                    last_sep = text.rfind(sep, start + self._chunk_size // 2, end)
                    if last_sep > start:
                        end = last_sep + len(sep)
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - self._chunk_overlap
            if start >= text_len:
                break

        return chunks
