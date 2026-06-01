"""Generation service with prompt templates and streaming."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Optional, Generator

import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from config import AppConfig

logger = logging.getLogger(__name__)

GENERATION_MODEL_CANDIDATES = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-2.5-pro",
]

SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided document context.

Rules:
- Answer ONLY using information from the provided context
- If the context does not contain enough information, say so clearly
- Cite specific parts of the context when possible
- Be concise and direct
- Do not make up or infer information not present in the context"""


@dataclass
class ChatMessage:
    """A single message in conversation history."""

    role: str  # "user" or "assistant"
    content: str


@dataclass
class GenerationResult:
    """Result from the generation service."""

    answer: str
    sources: list[str]
    tokens_used: int = 0
    latency_ms: float = 0.0


class GenerationService:
    """Handles LLM generation with prompt management and streaming."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        genai.configure(api_key=config.google_api_key)
        self._model = self._resolve_model(config.gemini_model)
        logger.info("GenerationService using model: %s", self._model)

    def _list_supported_models(self) -> list[str]:
        """Return models that support generateContent, if available."""
        try:
            models = genai.list_models()
        except Exception as e:
            logger.warning(
                "Failed to list generation models: %s", str(e)[:120]
            )
            return []

        supported = []
        for model in models:
            methods = getattr(model, "supported_generation_methods", None) or []
            if "generateContent" in methods:
                supported.append(model.name)

        return supported

    def _match_available_model(
        self, preferred: str, available: list[str]
    ) -> Optional[str]:
        if preferred in available:
            return preferred

        if not preferred.startswith("models/"):
            with_prefix = f"models/{preferred}"
            if with_prefix in available:
                return with_prefix

        return None

    def _resolve_model(self, preferred: str) -> str:
        """Resolve a working generation model from available options."""
        candidates = [preferred] + [
            m for m in GENERATION_MODEL_CANDIDATES if m != preferred
        ]
        available = self._list_supported_models()
        if available:
            resolved = []
            for candidate in candidates:
                match = self._match_available_model(candidate, available)
                if match and match not in resolved:
                    resolved.append(match)
            ordered = resolved + [m for m in available if m not in resolved]
        else:
            ordered = candidates

        if ordered:
            return ordered[0]

        logger.warning(
            "No generation model resolved, using config default: %s",
            preferred,
        )
        return preferred

    def _generate_content(self, prompt: str, config: GenerationConfig):
        """Generate content with a single model fallback on model errors."""
        for attempt in range(2):
            try:
                model = genai.GenerativeModel(self._model)
                return model.generate_content(prompt, generation_config=config)
            except Exception as e:
                if attempt == 0 and self._is_model_error(e):
                    refreshed = self._resolve_model(self._config.gemini_model)
                    if refreshed != self._model:
                        logger.info(
                            "Generation model updated: %s -> %s",
                            self._model,
                            refreshed,
                        )
                        self._model = refreshed
                        continue
                raise

        raise RuntimeError("Generation failed after model refresh")

    def _generate_content_stream(self, prompt: str, config: GenerationConfig):
        """Generate content stream with a single model fallback."""
        for attempt in range(2):
            try:
                model = genai.GenerativeModel(self._model)
                return model.generate_content(
                    prompt, generation_config=config, stream=True
                )
            except Exception as e:
                if attempt == 0 and self._is_model_error(e):
                    refreshed = self._resolve_model(self._config.gemini_model)
                    if refreshed != self._model:
                        logger.info(
                            "Generation model updated: %s -> %s",
                            self._model,
                            refreshed,
                        )
                        self._model = refreshed
                        continue
                raise

        raise RuntimeError("Generation stream failed after model refresh")

    @staticmethod
    def _is_model_error(error: Exception) -> bool:
        message = str(error).lower()
        return (
            "not found" in message
            or "not supported" in message
            or "unsupported" in message
        )

    def generate(
        self,
        query: str,
        context: str,
        history: Optional[list[ChatMessage]] = None,
    ) -> GenerationResult:
        """Generate a grounded answer from context.

        Args:
            query: User question.
            context: Retrieved document context.
            history: Optional conversation history.

        Returns:
            GenerationResult with answer and metadata.
        """
        prompt = self._build_prompt(query, context, history)

        config = GenerationConfig(
            temperature=0.3,
            top_p=0.95,
            max_output_tokens=2048,
        )

        start = time.monotonic()
        response = self._generate_content(prompt, config)
        latency_ms = (time.monotonic() - start) * 1000

        answer = response.text or ""
        tokens_used = getattr(response, "usage_metadata", None)
        total_tokens = (
            tokens_used.total_token_count if tokens_used else 0
        )

        logger.info(
            "Generated response: %d tokens, %.0fms latency",
            total_tokens,
            latency_ms,
        )

        return GenerationResult(
            answer=answer,
            sources=[context],
            tokens_used=total_tokens,
            latency_ms=latency_ms,
        )

    def generate_stream(
        self,
        query: str,
        context: str,
        history: Optional[list[ChatMessage]] = None,
    ) -> Generator[str, None, None]:
        """Stream a generated answer token by token.

        Args:
            query: User question.
            context: Retrieved document context.
            history: Optional conversation history.

        Yields:
            Text chunks as they are generated.
        """
        prompt = self._build_prompt(query, context, history)

        config = GenerationConfig(
            temperature=0.3,
            top_p=0.95,
            max_output_tokens=2048,
        )

        response = self._generate_content_stream(prompt, config)

        for chunk in response:
            if chunk.text:
                yield chunk.text

    def _build_prompt(
        self,
        query: str,
        context: str,
        history: Optional[list[ChatMessage]] = None,
    ) -> str:
        """Build the full prompt with context and history."""
        parts = [SYSTEM_PROMPT, ""]

        if history:
            parts.append("Conversation History:")
            for msg in history[-6:]:  # Last 3 turns
                parts.append(f"{msg.role.title()}: {msg.content}")
            parts.append("")

        parts.extend([
            "Document Context:",
            context,
            "",
            f"Question: {query}",
            "",
            "Answer:",
        ])

        return "\n".join(parts)
