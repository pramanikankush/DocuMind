"""Tests for config validation."""

import pytest

from config import AppConfig


class TestAppConfig:
    def test_valid_config(self):
        config = AppConfig(google_api_key="test-key-123")
        errors = config.validate()
        assert errors == []

    def test_missing_api_key(self):
        config = AppConfig(google_api_key="")
        errors = config.validate()
        assert len(errors) > 0
        assert "GOOGLE_API_KEY" in errors[0]

    def test_chunk_size_too_small(self):
        config = AppConfig(google_api_key="key", chunk_size=50)
        errors = config.validate()
        assert any("CHUNK_SIZE" in e for e in errors)

    def test_retrieval_top_k_zero(self):
        config = AppConfig(google_api_key="key", retrieval_top_k=0)
        errors = config.validate()
        assert any("RETRIEVAL_TOP_K" in e for e in errors)

    def test_rerank_exceeds_retrieval(self):
        config = AppConfig(
            google_api_key="key",
            retrieval_top_k=3,
            rerank_top_k=5,
        )
        errors = config.validate()
        assert any("RERANK_TOP_K" in e for e in errors)
