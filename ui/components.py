"""Reusable UI components for premium SaaS experience."""

from __future__ import annotations

import streamlit as st
from typing import Optional


def render_header() -> None:
    """Render the application header."""
    st.markdown("""
    <div style="
        padding: 1rem 0 2rem 0;
        border-bottom: 1px solid var(--color-border-subtle);
        margin-bottom: 2rem;
    ">
        <h1 style="
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            margin: 0;
            background: linear-gradient(135deg, #f0f0f5 0%, #9595a8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        ">DocuMind</h1>
        <p style="
            font-size: 0.85rem;
            color: var(--color-text-muted);
            margin: 0.25rem 0 0 0;
            letter-spacing: -0.01em;
        ">AI-powered document intelligence</p>
    </div>
    """, unsafe_allow_html=True)


def render_status_badge(status: str) -> None:
    """Render a status badge."""
    labels = {
        "idle": ("Ready", "ready"),
        "processing": ("Processing", "processing"),
        "ready": ("Index Ready", "ready"),
        "error": ("Error", "error"),
    }
    label, css_class = labels.get(status, ("Unknown", "error"))

    st.markdown(f"""
    <span class="status-badge {css_class}">
        <span style="width:6px;height:6px;border-radius:50%;background:currentColor;"></span>
        {label}
    </span>
    """, unsafe_allow_html=True)


def render_metric_card(value: str, label: str) -> None:
    """Render a metric card."""
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def render_empty_state(title: str, description: str, icon: str = "01") -> None:
    """Render an empty state with icon, title, and description."""
    st.markdown(f"""
    <div style="
        text-align: center;
        padding: 4rem 2rem;
        max-width: 400px;
        margin: 0 auto;
    ">
        <div style="
            font-size: 3rem;
            margin-bottom: 1rem;
            opacity: 0.15;
            font-weight: 700;
            font-family: var(--font-mono);
            letter-spacing: -0.05em;
        ">{icon}</div>
        <h3 style="
            font-size: 1.1rem;
            font-weight: 600;
            color: var(--color-text-primary);
            margin-bottom: 0.5rem;
            letter-spacing: -0.02em;
        ">{title}</h3>
        <p style="
            font-size: 0.85rem;
            color: var(--color-text-muted);
            line-height: 1.5;
            margin: 0;
        ">{description}</p>
    </div>
    """, unsafe_allow_html=True)


def render_source_card(source_text: str, index: int) -> None:
    """Render a source card in the expander."""
    truncated = source_text[:500] + "..." if len(source_text) > 500 else source_text
    st.markdown(f"""
    <div style="
        background: var(--color-bg-tertiary);
        border: 1px solid var(--color-border-subtle);
        border-radius: var(--radius-md);
        padding: 1rem;
        margin-bottom: 0.5rem;
        font-family: var(--font-mono);
        font-size: 0.8rem;
        color: var(--color-text-secondary);
        line-height: 1.5;
        white-space: pre-wrap;
        word-break: break-word;
    ">
        <div style="
            font-size: 0.7rem;
            color: var(--color-text-muted);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.5rem;
            font-family: var(--font-sans);
        ">Source {index}</div>
        {truncated}
    </div>
    """, unsafe_allow_html=True)


def render_processing_animation() -> None:
    """Render a processing animation."""
    st.markdown("""
    <div style="
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 1rem;
        background: var(--color-accent-soft);
        border-radius: var(--radius-md);
        border: 1px solid rgba(99, 102, 241, 0.2);
    ">
        <div class="animate-pulse" style="
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--color-accent);
        "></div>
        <span style="
            font-size: 0.85rem;
            color: var(--color-accent);
            font-weight: 500;
        ">Processing documents...</span>
    </div>
    """, unsafe_allow_html=True)


def render_chat_message(role: str, content: str) -> None:
    """Render a chat message with proper styling."""
    with st.chat_message(role, avatar="🧑" if role == "user" else "🤖"):
        st.markdown(content)
