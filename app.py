"""Docs RAG - AI-powered document intelligence.

Production-ready RAG chatbot with premium UX.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from config import AppConfig
from services.document import DocumentService
from services.embedding import EmbeddingService
from services.generation import GenerationService, ChatMessage
from services.retrieval import RetrievalService
from storage.vector_store import VectorStore
from ui.components import (
    render_header,
    render_status_badge,
    render_metric_card,
    render_empty_state,
    render_source_card,
)
from ui.styles import PREMIUM_CSS
from ui.states import SessionState
from utils.logger import setup_logging
from utils.validators import validate_query, validate_filename, sanitize_text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@st.cache_resource
def load_config() -> AppConfig:
    """Load and cache application configuration."""
    env_path = Path(__file__).parent / ".env"
    return AppConfig.from_env(env_path)


@st.cache_resource
def init_app_services(_config: AppConfig) -> dict:
    """Initialize and cache all services."""
    return {
        "document": DocumentService(_config),
        "embedding": EmbeddingService(_config),
        "generation": GenerationService(_config),
        "retrieval": RetrievalService(_config),
    }


def process_documents(
    files: list,
    services: dict,
    config: AppConfig,
) -> None:
    """Process uploaded PDFs into vector store."""
    SessionState.set_processing_status("processing")

    all_chunks = []
    for file in files:
        filename = file.name
        is_valid, error = validate_filename(filename)
        if not is_valid:
            st.error(f"Skipping {filename}: {error}")
            continue

        try:
            doc = services["document"].process_pdf(file, filename)
            all_chunks.extend(doc.chunks)
            st.success(f"Processed {filename}: {len(doc.chunks)} chunks")
        except ValueError as e:
            st.error(f"Error processing {filename}: {e}")
            continue
        except Exception as e:
            logger.exception("Unexpected error processing %s", filename)
            st.error(f"Failed to process {filename}")
            continue

    if not all_chunks:
        SessionState.set_processing_status("idle")
        return

    progress_bar = st.progress(0)
    status_text = st.empty()
    status_text.text("Creating embeddings…")

    def _update_progress(current: int, total: int) -> None:
        try:
            pct = int((current / total) * 100)
            progress_bar.progress(pct)
            status_text.text(f"Embedding {current}/{total} chunks…")
        except Exception:
            pass  # never let UI updates crash the pipeline

    try:
        embeddings = services["embedding"].embed_texts(
            all_chunks, progress_callback=_update_progress
        )
    except Exception as exc:
        progress_bar.empty()
        status_text.empty()
        st.error(f"Embedding failed: {exc}")
        logger.exception("embed_texts error")
        SessionState.set_processing_status("idle")
        return

    status_text.text("Building index…")

    store = VectorStore(config)
    store.build(embeddings, all_chunks)
    store.save()

    progress_bar.empty()
    status_text.empty()

    SessionState.set_vector_store(store)
    SessionState.set_chunks(all_chunks)
    SessionState.set_documents_processed(True)
    SessionState.set_processing_status("ready")

    logger.info("Processed %d total chunks from %d files", len(all_chunks), len(files))


def handle_query(
    query: str,
    services: dict,
    config: AppConfig,
) -> None:
    """Handle a user query with RAG pipeline."""
    is_valid, error = validate_query(query)
    if not is_valid:
        st.warning(error)
        return

    query = sanitize_text(query)

    store = SessionState.get_vector_store()
    if not store or not store.is_loaded:
        render_empty_state(
            "No documents loaded",
            "Upload and process documents first to start asking questions.",
            "02",
        )
        return

    SessionState.add_message("user", query)

    with st.spinner("Searching and generating..."):
        try:
            query_embedding = services["embedding"].embed_query(query)

            results = services["retrieval"].search(
                query_embedding, store.index, store.chunks
            )

            reranked = services["retrieval"].rerank(results)

            context = services["retrieval"].build_context(reranked)

            history = SessionState.get_history()

            result = services["generation"].generate(query, context, history)

            SessionState.add_message("assistant", result.answer)

            st.markdown("### Answer")
            st.write(result.answer)

            with st.expander("Sources", expanded=False):
                for i, r in enumerate(reranked):
                    render_source_card(r.text, i + 1)

            col1, col2, col3 = st.columns(3)
            with col1:
                render_metric_card(f"{result.tokens_used}", "Tokens")
            with col2:
                render_metric_card(f"{result.latency_ms:.0f}ms", "Latency")
            with col3:
                render_metric_card(f"{len(reranked)}", "Sources")

        except Exception as e:
            logger.exception("Query failed: %s", str(e))
            st.error("Failed to generate response. Please try again.")


def render_sidebar(config: AppConfig, services: dict) -> None:
    """Render the sidebar with document management."""
    with st.sidebar:
        st.markdown("""
        <div style="padding: 0.5rem 0 1.5rem 0; border-bottom: 1px solid var(--color-border-subtle);">
            <h2 style="
                font-size: 1rem;
                font-weight: 600;
                letter-spacing: -0.02em;
                margin: 0;
            ">Documents</h2>
        </div>
        """, unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Upload PDFs",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            help="Upload PDF documents to build your knowledge base",
        )

        if uploaded_files:
            st.markdown(f"""
            <div style="
                padding: 0.75rem;
                background: var(--color-accent-soft);
                border-radius: var(--radius-md);
                margin-bottom: 1rem;
            ">
                <span style="font-size: 0.8rem; color: var(--color-accent); font-weight: 500;">
                    {len(uploaded_files)} file{'s' if len(uploaded_files) > 1 else ''} selected
                </span>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Process Documents", use_container_width=True):
                process_documents(uploaded_files, services, config)

        st.markdown("<br>", unsafe_allow_html=True)

        store = SessionState.get_vector_store()
        if store and store.is_loaded:
            st.markdown("**Index Status**")
            render_status_badge("ready")

            col1, col2 = st.columns(2)
            with col1:
                render_metric_card(f"{store.chunk_count}", "Chunks")
            with col2:
                render_metric_card(
                    str(config.retrieval_top_k),
                    "Top-K",
                )

            st.markdown("<br>", unsafe_allow_html=True)

            if st.button("Clear Index", use_container_width=True, type="secondary"):
                store.clear()
                SessionState.set_vector_store(None)
                SessionState.set_chunks([])
                SessionState.set_documents_processed(False)
                SessionState.set_processing_status("idle")
                st.rerun()
        else:
            render_status_badge("idle")

        st.markdown("<br><br>", unsafe_allow_html=True)

        with st.expander("Settings", expanded=False):
            st.markdown(f"""
            <div style="font-size: 0.8rem; color: var(--color-text-muted); line-height: 1.6;">
                <p style="margin: 0;"><strong>Model:</strong> {config.gemini_model}</p>
                <p style="margin: 0;"><strong>Embedding:</strong> {config.embedding_model}</p>
                <p style="margin: 0;"><strong>Chunk size:</strong> {config.chunk_size}</p>
                <p style="margin: 0;"><strong>Chunk overlap:</strong> {config.chunk_overlap}</p>
                <p style="margin: 0;"><strong>Retrieval top-k:</strong> {config.retrieval_top_k}</p>
            </div>
            """, unsafe_allow_html=True)


def main() -> None:
    """Main application entry point."""
    st.set_page_config(
        page_title="DocuMind",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(PREMIUM_CSS, unsafe_allow_html=True)

    SessionState.initialize()

    try:
        config = load_config()
        errors = config.validate()
        if errors:
            for error in errors:
                st.error(error)
            return
    except ValueError as e:
        st.error(str(e))
        st.info("Create a `.env` file based on `.env.example` with your API key.")
        return

    services = init_app_services(config)

    render_header()
    render_sidebar(config, services)

    history = SessionState.get_history()

    if history:
        for msg in history:
            with st.chat_message(msg.role, avatar="🧑" if msg.role == "user" else "🤖"):
                st.markdown(msg.content)
    else:
        render_empty_state(
            "Start a conversation",
            "Upload documents in the sidebar, then ask questions about their content.",
            "01",
        )

    query = st.chat_input("Ask a question about your documents...")

    if query:
        with st.chat_message("user", avatar="🧑"):
            st.markdown(query)

        with st.chat_message("assistant", avatar="🤖"):
            handle_query(query, services, config)


if __name__ == "__main__":
    main()
