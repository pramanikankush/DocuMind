"""Session state management for Streamlit."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from services.generation import ChatMessage
from storage.vector_store import VectorStore


@dataclass
class SessionState:
    """Manages Streamlit session state with typed accessors."""

    @staticmethod
    def get_vector_store() -> Optional[VectorStore]:
        """Get the vector store from session state."""
        import streamlit as st
        return st.session_state.get("vector_store")

    @staticmethod
    def set_vector_store(store: VectorStore) -> None:
        """Store the vector store in session state."""
        import streamlit as st
        st.session_state["vector_store"] = store

    @staticmethod
    def get_chunks() -> list[str]:
        """Get the document chunks from session state."""
        import streamlit as st
        return st.session_state.get("chunks", [])

    @staticmethod
    def set_chunks(chunks: list[str]) -> None:
        """Store document chunks in session state."""
        import streamlit as st
        st.session_state["chunks"] = chunks

    @staticmethod
    def get_history() -> list[ChatMessage]:
        """Get conversation history from session state."""
        import streamlit as st
        raw = st.session_state.get("history", [])
        return [ChatMessage(role=m["role"], content=m["content"]) for m in raw]

    @staticmethod
    def add_message(role: str, content: str) -> None:
        """Add a message to conversation history."""
        import streamlit as st
        if "history" not in st.session_state:
            st.session_state["history"] = []
        st.session_state["history"].append({"role": role, "content": content})

    @staticmethod
    def clear_history() -> None:
        """Clear conversation history."""
        import streamlit as st
        st.session_state["history"] = []

    @staticmethod
    def get_documents_processed() -> bool:
        """Check if documents have been processed."""
        import streamlit as st
        return st.session_state.get("documents_processed", False)

    @staticmethod
    def set_documents_processed(value: bool) -> None:
        """Mark documents as processed."""
        import streamlit as st
        st.session_state["documents_processed"] = value

    @staticmethod
    def get_processing_status() -> str:
        """Get current processing status."""
        import streamlit as st
        return st.session_state.get("processing_status", "idle")

    @staticmethod
    def set_processing_status(status: str) -> None:
        """Set processing status."""
        import streamlit as st
        st.session_state["processing_status"] = status

    @staticmethod
    def initialize() -> None:
        """Initialize all session state defaults."""
        import streamlit as st
        defaults = {
            "vector_store": None,
            "chunks": [],
            "history": [],
            "documents_processed": False,
            "processing_status": "idle",
        }
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
