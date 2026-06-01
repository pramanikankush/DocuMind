"""Custom CSS and theming for premium SaaS appearance."""

PREMIUM_CSS = """
<style>
/* === Google Fonts === */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* === CSS Variables === */
:root {
    --color-bg: #0a0a0f;
    --color-bg-secondary: #12121a;
    --color-bg-tertiary: #1a1a25;
    --color-surface: #1e1e2a;
    --color-surface-hover: #252535;
    --color-border: #2a2a3a;
    --color-border-subtle: #1f1f2f;
    --color-text-primary: #f0f0f5;
    --color-text-secondary: #9595a8;
    --color-text-muted: #65657a;
    --color-accent: #6366f1;
    --color-accent-hover: #818cf8;
    --color-accent-soft: rgba(99, 102, 241, 0.12);
    --color-success: #22c55e;
    --color-success-soft: rgba(34, 197, 94, 0.12);
    --color-warning: #f59e0b;
    --color-error: #ef4444;
    --color-error-soft: rgba(239, 68, 68, 0.12);
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 16px;
    --radius-xl: 20px;
    --shadow-sm: 0 1px 2px rgba(0,0,0,0.3);
    --shadow-md: 0 4px 12px rgba(0,0,0,0.4);
    --shadow-lg: 0 8px 32px rgba(0,0,0,0.5);
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
    --transition: 200ms cubic-bezier(0.4, 0, 0.2, 1);
}

/* === Global Reset === */
.stApp {
    background: var(--color-bg) !important;
    color: var(--color-text-primary) !important;
    font-family: var(--font-sans) !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

/* === Sidebar === */
[data-testid="stSidebar"] {
    background: var(--color-bg-secondary) !important;
    border-right: 1px solid var(--color-border) !important;
}

[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--color-text-primary) !important;
}

/* === Typography === */
h1, h2, h3, h4, h5, h6 {
    font-family: var(--font-sans) !important;
    color: var(--color-text-primary) !important;
    letter-spacing: -0.02em !important;
}

.stMarkdown p {
    color: var(--color-text-secondary) !important;
    line-height: 1.6 !important;
}

/* === Chat Container === */
[data-testid="stChatMessage"] {
    background: var(--color-surface) !important;
    border: 1px solid var(--color-border-subtle) !important;
    border-radius: var(--radius-lg) !important;
    padding: 1.25rem !important;
    margin-bottom: 0.75rem !important;
    transition: border-color var(--transition) !important;
}

[data-testid="stChatMessage"]:hover {
    border-color: var(--color-border) !important;
}

[data-testid="stChatMessage"][data-testid]:nth-of-type(1) {
    background: var(--color-bg-secondary) !important;
}

/* === Chat Input === */
[data-testid="stChatInput"] {
    background: var(--color-surface) !important;
    border: 1px solid var(--color-border) !important;
    border-radius: var(--radius-lg) !important;
    transition: border-color var(--transition) !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: var(--color-accent) !important;
    box-shadow: 0 0 0 3px var(--color-accent-soft) !important;
}

[data-testid="stChatInput"] textarea {
    color: var(--color-text-primary) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.95rem !important;
}

/* === Buttons === */
.stButton > button {
    background: var(--color-accent) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-md) !important;
    font-family: var(--font-sans) !important;
    font-weight: 500 !important;
    letter-spacing: -0.01em !important;
    padding: 0.6rem 1.5rem !important;
    transition: all var(--transition) !important;
    box-shadow: var(--shadow-sm) !important;
}

.stButton > button:hover {
    background: var(--color-accent-hover) !important;
    box-shadow: var(--shadow-md) !important;
    transform: translateY(-1px) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
    box-shadow: var(--shadow-sm) !important;
}

.stButton > button:focus-visible {
    outline: 2px solid var(--color-accent) !important;
    outline-offset: 2px !important;
}

/* === Secondary Buttons === */
.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
    background: var(--color-surface) !important;
    color: var(--color-text-primary) !important;
    border: 1px solid var(--color-border) !important;
}

.stButton > button[kind="secondary"]:hover {
    background: var(--color-surface-hover) !important;
    border-color: var(--color-text-muted) !important;
}

/* === File Uploader === */
[data-testid="stFileUploader"] {
    background: var(--color-surface) !important;
    border: 2px dashed var(--color-border) !important;
    border-radius: var(--radius-lg) !important;
    padding: 2rem !important;
    transition: all var(--transition) !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--color-accent) !important;
    background: var(--color-accent-soft) !important;
}

[data-testid="stFileUploader"] small {
    color: var(--color-text-secondary) !important;
}

/* === Success/Warning/Error Boxes === */
.stSuccess {
    background: var(--color-success-soft) !important;
    border: 1px solid rgba(34, 197, 94, 0.3) !important;
    border-radius: var(--radius-md) !important;
    color: var(--color-success) !important;
}

.stWarning {
    background: rgba(245, 158, 11, 0.12) !important;
    border: 1px solid rgba(245, 158, 11, 0.3) !important;
    border-radius: var(--radius-md) !important;
}

.stError {
    background: var(--color-error-soft) !important;
    border: 1px solid rgba(239, 68, 68, 0.3) !important;
    border-radius: var(--radius-md) !important;
    color: var(--color-error) !important;
}

.stInfo {
    background: var(--color-accent-soft) !important;
    border: 1px solid rgba(99, 102, 241, 0.3) !important;
    border-radius: var(--radius-md) !important;
}

/* === Expander === */
[data-testid="stExpander"] {
    background: var(--color-surface) !important;
    border: 1px solid var(--color-border-subtle) !important;
    border-radius: var(--radius-md) !important;
}

[data-testid="stExpander"] summary {
    color: var(--color-text-secondary) !important;
}

/* === Spinner === */
.stSpinner > div {
    border-color: var(--color-accent) transparent transparent transparent !important;
}

/* === Text Input === */
.stTextInput > div > div > input {
    background: var(--color-surface) !important;
    color: var(--color-text-primary) !important;
    border: 1px solid var(--color-border) !important;
    border-radius: var(--radius-md) !important;
    font-family: var(--font-sans) !important;
}

.stTextInput > div > div > input:focus {
    border-color: var(--color-accent) !important;
    box-shadow: 0 0 0 3px var(--color-accent-soft) !important;
}

/* === Scrollbar === */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}

::-webkit-scrollbar-track {
    background: transparent;
}

::-webkit-scrollbar-thumb {
    background: var(--color-border);
    border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--color-text-muted);
}

/* === Animations === */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.animate-fade-in {
    animation: fadeIn 0.3s ease-out;
}

.animate-pulse {
    animation: pulse 2s ease-in-out infinite;
}

/* === Custom Components === */
.metric-card {
    background: var(--color-surface);
    border: 1px solid var(--color-border-subtle);
    border-radius: var(--radius-md);
    padding: 1rem 1.25rem;
    transition: all var(--transition);
}

.metric-card:hover {
    border-color: var(--color-border);
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
}

.metric-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--color-text-primary);
    letter-spacing: -0.03em;
    line-height: 1;
}

.metric-label {
    font-size: 0.75rem;
    color: var(--color-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.25rem;
}

.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.375rem;
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 500;
    letter-spacing: 0.02em;
}

.status-badge.ready {
    background: var(--color-success-soft);
    color: var(--color-success);
}

.status-badge.processing {
    background: var(--color-accent-soft);
    color: var(--color-accent);
}

.status-badge.error {
    background: var(--color-error-soft);
    color: var(--color-error);
}
</style>
"""
