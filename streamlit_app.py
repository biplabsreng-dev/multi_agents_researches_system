import os
import time
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from pipeline import run_research_pipeline

load_dotenv()

st.set_page_config(
    page_title="The Research Desk",
    page_icon="🖋️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Theme — "field research desk / case file" aesthetic:
# ink-navy workspace, parchment report card, amber/teal case-status stamps.
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');

:root {
    --ink: #171e29;
    --ink-2: #1f2a3a;
    --panel: #212d3e;
    --panel-line: #32415a;
    --parchment: #f6f1e3;
    --parchment-line: #ddd2ae;
    --accent: #d8973c;
    --accent-dim: #8a6428;
    --teal: #4fb3a1;
    --danger: #c1584f;
    --text-hi: #eef1f6;
    --text-mid: #aab6c8;
    --text-ink: #2a2318;
}

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: var(--ink); color: var(--text-hi); }

/* ---- Header / masthead ---- */
.desk-masthead {
    border-bottom: 2px solid var(--panel-line);
    padding-bottom: 18px;
    margin-bottom: 28px;
}
.desk-eyebrow {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    letter-spacing: 3px;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 6px;
}
.desk-title {
    font-family: 'Source Serif 4', serif;
    font-weight: 700;
    font-size: 40px;
    color: var(--text-hi);
    margin: 0;
}
.desk-sub {
    font-family: 'Inter', sans-serif;
    color: var(--text-mid);
    font-size: 15px;
    margin-top: 6px;
}

/* ---- Sidebar ---- */
section[data-testid="stSidebar"] {
    background: var(--ink-2);
    border-right: 1px solid var(--panel-line);
}
section[data-testid="stSidebar"] .desk-eyebrow { margin-top: 4px; }

/* ---- Case file step tracker (signature element) ---- */
.case-step {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 14px 16px;
    border: 1px solid var(--panel-line);
    border-radius: 3px;
    background: var(--panel);
    margin-bottom: 10px;
    transition: border-color 0.2s ease, background 0.2s ease;
}
.case-step.active { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent) inset; }
.case-step.done { border-color: var(--teal); }
.case-step.error { border-color: var(--danger); }
.case-seal {
    flex-shrink: 0;
    width: 34px; height: 34px;
    border-radius: 50%;
    border: 2px solid var(--panel-line);
    display: flex; align-items: center; justify-content: center;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 13px; font-weight: 600;
    color: var(--text-mid);
}
.case-step.active .case-seal { border-color: var(--accent); color: var(--accent); }
.case-step.done .case-seal { border-color: var(--teal); background: var(--teal); color: var(--ink); }
.case-step.error .case-seal { border-color: var(--danger); background: var(--danger); color: var(--ink); }
.case-body { flex: 1; }
.case-code {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 1.5px;
    color: var(--text-mid);
    text-transform: uppercase;
}
.case-title { font-size: 15px; color: var(--text-hi); margin-top: 2px; }
.case-status {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    margin-top: 4px;
}
.case-status.pending { color: var(--text-mid); }
.case-status.active { color: var(--accent); }
.case-status.done { color: var(--teal); }
.case-status.error { color: var(--danger); }

/* ---- Parchment report card ---- */
.parchment {
    background: var(--parchment);
    color: var(--text-ink);
    border: 1px solid var(--parchment-line);
    border-radius: 2px;
    padding: 36px 40px;
    font-family: 'Source Serif 4', serif;
    font-size: 16.5px;
    line-height: 1.7;
    box-shadow: 0 8px 24px rgba(0,0,0,0.25);
}
.parchment h1, .parchment h2, .parchment h3 { font-family: 'Source Serif 4', serif; color: var(--text-ink); }
.parchment-stamp {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--accent-dim);
    border-bottom: 1px dashed var(--parchment-line);
    padding-bottom: 10px;
    margin-bottom: 18px;
}

/* Buttons */
.stButton > button {
    background: var(--accent);
    color: var(--ink);
    border: none;
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    font-size: 13px;
    border-radius: 2px;
    padding: 10px 22px;
}
.stButton > button:hover { background: #e8ab55; color: var(--ink); }

/* Tabs */
.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: var(--text-mid);
}
.stTabs [aria-selected="true"] { color: var(--accent) !important; }

/* Text areas / inputs */
.stTextInput input, .stTextArea textarea {
    background: var(--panel);
    color: var(--text-hi);
    border: 1px solid var(--panel-line);
}

hr { border-color: var(--panel-line); }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "case_result" not in st.session_state:
    st.session_state.case_result = None
if "case_topic" not in st.session_state:
    st.session_state.case_topic = None
if "case_timestamp" not in st.session_state:
    st.session_state.case_timestamp = None

STEP_LABELS = {
    1: "Search agent gathering sources",
    2: "Reader agent scraping top source",
    3: "Writer drafting the report",
    4: "Critic reviewing the report",
}

# ---------------------------------------------------------------------------
# Sidebar — configuration console
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="desk-eyebrow">Case Configuration</div>', unsafe_allow_html=True)
    st.markdown("### Credentials & Model")

    openai_key_input = st.text_input(
        "OpenAI API key",
        value=os.getenv("OPENAI_API_KEY", ""),
        type="password",
        help="Falls back to OPENAI_API_KEY in your .env if left blank.",
    )
    tavily_key_input = st.text_input(
        "Tavily API key",
        value=os.getenv("TAVILY_API_KEY", ""),
        type="password",
        help="Falls back to TAVILY_API_KEY in your .env if left blank.",
    )

    model_choice = st.selectbox(
        "Model",
        options=["gpt-4o-mini", "gpt-4o", "gpt-4.1-mini", "gpt-4.1"],
        index=0,
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.0, 0.1)

    st.markdown("---")
    st.markdown('<div class="desk-eyebrow">About this desk</div>', unsafe_allow_html=True)
    st.caption(
        "A four-agent pipeline: a search agent finds sources, a reader agent "
        "scrapes the most relevant one, a writer chain drafts the report, "
        "and a critic chain reviews it — all built on LangChain + LCEL."
    )

if openai_key_input:
    os.environ["OPENAI_API_KEY"] = openai_key_input
if tavily_key_input:
    os.environ["TAVILY_API_KEY"] = tavily_key_input

# ---------------------------------------------------------------------------
# Masthead
# ---------------------------------------------------------------------------
st.markdown("""
<div class="desk-masthead">
    <div class="desk-eyebrow">Multi-Agent Research System</div>
    <div class="desk-title">The Research Desk</div>
    <div class="desk-sub">Open a case on any topic — four agents work it in sequence, from source-gathering to a reviewed final report.</div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Case intake
# ---------------------------------------------------------------------------
col_input, col_button = st.columns([5, 1])
with col_input:
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. The impact of quantum computing on modern cryptography",
        label_visibility="collapsed",
    )
with col_button:
    run_clicked = st.button("Open Case", use_container_width=True)

missing_keys = []
if not os.getenv("OPENAI_API_KEY"):
    missing_keys.append("OpenAI API key")
if not os.getenv("TAVILY_API_KEY"):
    missing_keys.append("Tavily API key")

if run_clicked:
    if not topic.strip():
        st.warning("Enter a topic before opening a case.")
    elif missing_keys:
        st.error(f"Missing: {', '.join(missing_keys)}. Add them in the sidebar to proceed.")
    else:
        st.session_state.case_result = None
        st.session_state.case_topic = topic.strip()
        st.session_state.case_timestamp = datetime.now().strftime("%b %d, %Y · %H:%M")

        step_placeholders = {n: st.empty() for n in STEP_LABELS}
        step_status = {n: "pending" for n in STEP_LABELS}

        def render_steps():
            for n, label in STEP_LABELS.items():
                status = step_status[n]
                seal = "✓" if status == "done" else ("✕" if status == "error" else f"{n:02d}")
                status_text = {
                    "pending": "awaiting",
                    "active": "in progress…",
                    "done": "complete",
                    "error": "failed",
                }[status]
                step_placeholders[n].markdown(f"""
<div class="case-step {status}">
    <div class="case-seal">{seal}</div>
    <div class="case-body">
        <div class="case-code">Step {n:02d} / 04</div>
        <div class="case-title">{label}</div>
        <div class="case-status {status}">{status_text}</div>
    </div>
</div>
""", unsafe_allow_html=True)

        render_steps()

        def progress_callback(step, title, status, payload):
            step_status[step] = "active" if status == "running" else status
            render_steps()

        try:
            with st.spinner("Working the case…"):
                result = run_research_pipeline(
                    topic.strip(),
                    model=model_choice,
                    temperature=temperature,
                    progress_callback=progress_callback,
                )
            st.session_state.case_result = result
            st.success("Case closed — report ready below.")
        except Exception as e:
            st.error(f"The pipeline hit a snag: {e}")

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
if st.session_state.case_result:
    result = st.session_state.case_result
    st.markdown("---")
    st.markdown(f'<div class="desk-eyebrow">Case File · {st.session_state.case_timestamp}</div>', unsafe_allow_html=True)

    tab_report, tab_critic, tab_search, tab_scrape = st.tabs(
        ["Final Report", "Critic's Review", "Search Results", "Scraped Source"]
    )

    with tab_report:
        st.markdown(f"""
<div class="parchment">
<div class="parchment-stamp">Subject: {st.session_state.case_topic}</div>
{result['report']}
</div>
""", unsafe_allow_html=True)
        st.download_button(
            "Download report (.md)",
            data=result["report"],
            file_name=f"research_report_{st.session_state.case_topic[:30].replace(' ', '_')}.md",
            mime="text/markdown",
        )

    with tab_critic:
        st.markdown(result["feedback"])

    with tab_search:
        st.text(result["search_results"])

    with tab_scrape:
        st.text(result["scraped_content"])
else:
    st.info("No case open yet. Enter a topic above and click **Open Case** to begin.")
