"""Tests for retrieval service."""

import numpy as np
import pytest
from unittest.mock import MagicMock

from config import AppConfig
from services.retrieval import RetrievalService, SearchResult


@pytest.fixture
def config():
    return AppConfig(google_api_key="test-key")


@pytest.fixture
def service(config):
    return RetrievalService(config)


class TestRetrievalService:
    def test_build_context(self, service):
        results = [
            SearchResult(text="chunk one", score=0.9, index=0),
            SearchResult(text="chunk two", score=0.7, index=1),
        ]
        context = service.build_context(results)
        assert "chunk one" in context
        assert "chunk two" in context
        assert "---" in context

    def test_rerank(self, service):
        results = [
            SearchResult(text="low", score=0.3, index=0),
            SearchResult(text="high", score=0.9, index=1),
            SearchResult(text="mid", score=0.6, index=2),
            SearchResult(text="higher", score=0.85, index=3),
        ]
        reranked = service.rerank(results, top_k=2)
        assert len(reranked) == 2
        assert reranked[0].text == "high"
        assert reranked[1].text == "higher"

    def test_rerank_empty(self, service):
        result = service.rerank([], top_k=3)
        assert result == []

    def test_build_context_empty(self, service):
        context = service.build_context([])
        assert context == ""
