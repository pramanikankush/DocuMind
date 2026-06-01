"""Tests for document service."""

import io
import pytest
from unittest.mock import MagicMock, patch

from config import AppConfig
from services.document import DocumentService


@pytest.fixture
def config():
    return AppConfig(google_api_key="test-key")


@pytest.fixture
def service(config):
    return DocumentService(config)


class TestDocumentService:
    def test_chunk_text_short(self, service):
        result = service._chunk_text("Hello world")
        assert len(result) == 1
        assert result[0] == "Hello world"

    def test_chunk_text_empty(self, service):
        result = service._chunk_text("")
        assert result == []

    def test_chunk_text_long(self, service):
        text = "word " * 200
        result = service._chunk_text(text)
        assert len(result) > 1

    def test_chunk_preserves_content(self, service):
        text = "A" * 1000
        result = service._chunk_text(text)
        joined = "".join(result)
        assert "A" * 100 in joined

    @patch("services.document.PyPDF2.PdfReader")
    def test_extract_text_invalid_pdf(self, mock_reader, service):
        mock_reader.side_effect = Exception("Invalid PDF")
        file = MagicMock()
        with pytest.raises(ValueError, match="Invalid PDF"):
            service.process_pdf(file, "test.pdf")
