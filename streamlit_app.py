"""
Research Agent — Streamlit Frontend
Connects to the Flask backend API and provides an interactive research UI.
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from config import Config

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a Bug": None,
        "About": "# Research Agent\nPowered by IBM WatsonX AI",
    },
)

API_BASE = Config.FLASK_API_URL

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
/* ============================================================
   LIGHT THEME — Research Agent
   Palette:
     Page bg      #f4f6fb   (soft sky-blue tint)
     Surface      #ffffff   (pure white cards)
     Surface-alt  #eef2ff   (lavender tint for alternates)
     Border       #d1d9f0   (cool blue-grey)
     Text         #1a1f36   (deep ink)
     Muted        #5a6482   (cool grey)
     Accent-blue  #3b6fd4   (cornflower blue — primary)
     Accent-teal  #0ea5a0   (teal — secondary)
     Accent-purple#6d44c8   (violet — ArXiv)
     Success      #15803d
     Warning      #b45309
   ============================================================ */

/* ---- Global page background ---- */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #f4f6fb !important;
    color: #1a1f36 !important;
    font-family: 'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif;
}

/* ---- Main content area ---- */
[data-testid="stMain"], .main .block-container {
    background-color: #f4f6fb !important;
    padding-top: 1.5rem !important;
}

/* ---- Sidebar ---- */
[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #d1d9f0 !important;
}
[data-testid="stSidebar"] * { color: #1a1f36 !important; }
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown small { color: #5a6482 !important; }

/* ---- Tabs ---- */
[data-baseweb="tab-list"] {
    background-color: #eef2ff !important;
    border-radius: 10px !important;
    padding: 4px !important;
    gap: 2px !important;
}
[data-baseweb="tab"] {
    background-color: transparent !important;
    border-radius: 8px !important;
    color: #5a6482 !important;
    font-weight: 500 !important;
    padding: 6px 16px !important;
    transition: background 0.15s, color 0.15s !important;
}
[aria-selected="true"][data-baseweb="tab"] {
    background-color: #ffffff !important;
    color: #3b6fd4 !important;
    font-weight: 700 !important;
    box-shadow: 0 1px 4px rgba(59,111,212,0.15) !important;
}

/* ---- Streamlit widgets ---- */
.stTextInput input, .stTextArea textarea, .stSelectbox select,
div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea {
    background-color: #ffffff !important;
    border: 1px solid #c3cde8 !important;
    border-radius: 8px !important;
    color: #1a1f36 !important;
    font-size: 0.95rem !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #3b6fd4 !important;
    box-shadow: 0 0 0 3px rgba(59,111,212,0.12) !important;
    outline: none !important;
}

/* ---- Buttons ---- */
.stButton > button {
    background-color: #3b6fd4 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.25rem !important;
    transition: background 0.15s, box-shadow 0.15s !important;
}
.stButton > button:hover {
    background-color: #2d59b8 !important;
    box-shadow: 0 2px 8px rgba(59,111,212,0.25) !important;
}
.stButton > button[kind="secondary"] {
    background-color: #eef2ff !important;
    color: #3b6fd4 !important;
    border: 1px solid #c3cde8 !important;
}

/* ---- Download button ---- */
.stDownloadButton > button {
    background-color: #0ea5a0 !important;
    color: #ffffff !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
.stDownloadButton > button:hover { background-color: #0b8a86 !important; }

/* ---- Expanders ---- */
[data-testid="stExpander"] {
    background-color: #ffffff !important;
    border: 1px solid #d1d9f0 !important;
    border-radius: 10px !important;
    margin-bottom: 0.6rem !important;
}
[data-testid="stExpander"] summary {
    color: #1a1f36 !important;
    font-weight: 600 !important;
    padding: 0.75rem 1rem !important;
}

/* ---- Sliders ---- */
[data-testid="stSlider"] [role="slider"] {
    background-color: #3b6fd4 !important;
}
[data-testid="stSliderTrack"] { background-color: #c3cde8 !important; }

/* ---- Checkboxes ---- */
.stCheckbox label span { color: #1a1f36 !important; }

/* ---- Alerts / Toasts ---- */
[data-testid="stAlert"][data-baseweb="notification"][kind="success"] {
    background-color: #dcfce7 !important;
    border-left-color: #15803d !important;
    color: #14532d !important;
    border-radius: 8px !important;
}
[data-testid="stAlert"][kind="warning"],
div[data-testid="stWarning"] {
    background-color: #fef9c3 !important;
    border-left-color: #b45309 !important;
    color: #78350f !important;
    border-radius: 8px !important;
}
[data-testid="stAlert"][kind="error"],
div[data-testid="stError"] {
    background-color: #fee2e2 !important;
    border-left-color: #dc2626 !important;
    color: #7f1d1d !important;
    border-radius: 8px !important;
}
div[data-testid="stInfo"] {
    background-color: #dbeafe !important;
    border-left-color: #3b6fd4 !important;
    color: #1e3a8a !important;
    border-radius: 8px !important;
}

/* ---- Code blocks ---- */
code, pre, [data-testid="stCode"] {
    background-color: #eef2ff !important;
    border: 1px solid #d1d9f0 !important;
    border-radius: 6px !important;
    color: #3b6fd4 !important;
    font-size: 0.85rem !important;
}

/* ---- Metric widgets ---- */
[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 1px solid #d1d9f0 !important;
    border-radius: 10px !important;
    padding: 0.8rem 1rem !important;
}

/* ---- Spinner ---- */
[data-testid="stSpinner"] p { color: #3b6fd4 !important; }

/* ---- Dataframes / Tables ---- */
[data-testid="stDataFrame"] { border-radius: 8px !important; overflow: hidden !important; }
thead th {
    background-color: #eef2ff !important;
    color: #1a1f36 !important;
    font-weight: 700 !important;
    border-bottom: 2px solid #c3cde8 !important;
}
tbody tr:nth-child(even) { background-color: #f8f9ff !important; }
tbody tr:hover { background-color: #eef2ff !important; }

/* ---- Hero banner ---- */
.hero-banner {
    background: linear-gradient(135deg, #e8eeff 0%, #dce8ff 50%, #e4f0ff 100%);
    color: #1a1f36;
    padding: 2rem 2.5rem;
    border-radius: 14px;
    margin-bottom: 1.5rem;
    border: 1px solid #c3cde8;
    box-shadow: 0 2px 12px rgba(59,111,212,0.10);
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 800;
    margin: 0;
    color: #1a1f36;
    letter-spacing: -0.02em;
}
.hero-subtitle {
    font-size: 1rem;
    color: #5a6482;
    margin: 6px 0 0 0;
}

/* ---- Content cards ---- */
.info-card {
    background: #f0f5ff;
    border: 1px solid #c3cde8;
    border-left: 4px solid #3b6fd4;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
}
.result-card {
    background: #ffffff;
    border: 1px solid #d1d9f0;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 6px rgba(59,111,212,0.07);
    color: #1a1f36;
    line-height: 1.65;
}
.result-card strong, .result-card b { color: #1a1f36; }
.result-card a { color: #3b6fd4; text-decoration: underline; }

.arxiv-card {
    background: #f5f0ff;
    border: 1px solid #d4c8f5;
    border-left: 4px solid #6d44c8;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
    color: #1a1f36;
}
.arxiv-card a { color: #6d44c8; }

.wiki-card {
    background: #f0fbff;
    border: 1px solid #b8e4f5;
    border-left: 4px solid #0ea5a0;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
    color: #1a1f36;
}
.wiki-card a { color: #0ea5a0; }

/* ---- Metric cards ---- */
.metric-card {
    text-align: center;
    padding: 1.1rem 1rem;
    background: #ffffff;
    border-radius: 10px;
    border: 1px solid #d1d9f0;
    box-shadow: 0 1px 4px rgba(59,111,212,0.07);
}
.metric-num {
    font-size: 2rem;
    font-weight: 800;
    color: #3b6fd4;
    line-height: 1.1;
}
.metric-label {
    font-size: 0.75rem;
    color: #5a6482;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 4px;
}

/* ---- Status badges ---- */
.badge-green {
    display: inline-block; padding: 3px 11px; border-radius: 999px;
    background: #dcfce7; color: #15803d;
    font-size: 0.75rem; font-weight: 700;
    border: 1px solid #bbf7d0;
}
.badge-blue {
    display: inline-block; padding: 3px 11px; border-radius: 999px;
    background: #dbeafe; color: #1d4ed8;
    font-size: 0.75rem; font-weight: 700;
    border: 1px solid #bfdbfe;
}
.badge-purple {
    display: inline-block; padding: 3px 11px; border-radius: 999px;
    background: #ede9fe; color: #6d28d9;
    font-size: 0.75rem; font-weight: 700;
    border: 1px solid #ddd6fe;
}
.badge-teal {
    display: inline-block; padding: 3px 11px; border-radius: 999px;
    background: #ccfbf1; color: #0f766e;
    font-size: 0.75rem; font-weight: 700;
    border: 1px solid #99f6e4;
}

/* ---- Sidebar section labels ---- */
.sidebar-section {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #3b6fd4;
    font-weight: 700;
    margin: 1.1rem 0 0.35rem 0;
    padding-bottom: 3px;
    border-bottom: 1px solid #d1d9f0;
}

/* ---- Chat bubbles ---- */
.chat-user {
    background: #dbeafe;
    border: 1px solid #bfdbfe;
    border-radius: 14px 14px 4px 14px;
    padding: 0.8rem 1.1rem;
    margin: 0.5rem 0 0.5rem 3.5rem;
    color: #1e3a5f;
    font-size: 0.95rem;
    line-height: 1.6;
}
.chat-ai {
    background: #f0f5ff;
    border: 1px solid #c3cde8;
    border-radius: 14px 14px 14px 4px;
    padding: 0.8rem 1.1rem;
    margin: 0.5rem 3.5rem 0.5rem 0;
    color: #1a1f36;
    font-size: 0.95rem;
    line-height: 1.6;
}

/* ---- Section divider ---- */
hr.section-divider {
    border: none;
    border-top: 1px solid #d1d9f0;
    margin: 1.5rem 0;
}

/* ---- Headings inside content ---- */
h1, h2, h3, h4 { color: #1a1f36 !important; }
h3 { border-bottom: 2px solid #eef2ff; padding-bottom: 0.3rem; }

/* ---- Footer ---- */
footer, [data-testid="stFooter"] { display: none !important; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "research_results" not in st.session_state:
    st.session_state.research_results = None
if "selected_model" not in st.session_state:
    st.session_state.selected_model = Config.DEFAULT_MODEL
if "api_online" not in st.session_state:
    st.session_state.api_online = False


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------
def api_get(endpoint: str):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=10)
        return r.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}


def api_post(endpoint: str, payload: dict, timeout: int = 180):
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=timeout)
        return r.json()
    except requests.exceptions.ConnectionError:
        return {"status": "error", "message": "Cannot connect to the Flask API. Make sure app.py is running."}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def check_api_health():
    result = api_get("/api/health")
    return result.get("status") == "success"


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🔬 Research Agent")
    st.markdown("*Powered by IBM WatsonX AI*")
    st.markdown("---")

    # API status
    if st.button("🔄 Check API Status", use_container_width=True):
        st.session_state.api_online = check_api_health()

    if st.session_state.api_online:
        st.success("✅ Flask API: Online")
    else:
        st.warning("⚠️ Flask API: Offline\nRun `python app.py` first.")

    st.markdown('<div class="sidebar-section">Model Settings</div>', unsafe_allow_html=True)
    model_options = [
        "ibm/granite-13b-instruct-v2",
        "ibm/granite-20b-multilingual",
        "meta-llama/llama-3-70b-instruct",
        "mistralai/mixtral-8x7b-instruct-v01",
        "ibm/granite-3-8b-instruct",
    ]
    st.session_state.selected_model = st.selectbox(
        "WatsonX Model",
        options=model_options,
        index=0,
        label_visibility="collapsed",
    )

    st.markdown('<div class="sidebar-section">Search Sources</div>', unsafe_allow_html=True)
    use_web = st.checkbox("🌐 Web Search (DuckDuckGo)", value=True)
    use_wiki = st.checkbox("📖 Wikipedia", value=True)
    use_arxiv = st.checkbox("📄 ArXiv Papers", value=True)

    st.markdown('<div class="sidebar-section">Parameters</div>', unsafe_allow_html=True)
    max_results = st.slider("Max search results", 2, 10, 5)
    summary_style = st.selectbox("Summary style", ["concise", "detailed", "bullet", "academic"])

    st.markdown("---")
    st.markdown('<div class="sidebar-section">WatsonX Config</div>', unsafe_allow_html=True)
    st.code(f"URL: {Config.WATSONX_URL[:35]}...\nProject: {Config.WATSONX_PROJECT_ID[:18]}...", language="text")

    st.markdown("---")
    st.caption("© 2024 Research Agent · IBM WatsonX")


# ---------------------------------------------------------------------------
# Hero banner
# ---------------------------------------------------------------------------
st.markdown("""
<div class="hero-banner">
  <div>
    <h1 class="hero-title">🔬 Research Agent</h1>
    <p class="hero-subtitle">AI-powered research assistant using IBM WatsonX · Web · Wikipedia · ArXiv</p>
  </div>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Main Tabs
# ---------------------------------------------------------------------------
tab_research, tab_summarize, tab_ask, tab_chat, tab_url, tab_about = st.tabs([
    "🧪 Research", "📝 Summarize", "❓ Ask AI", "💬 Chat", "🔗 URL Analyzer", "ℹ️ About"
])


# ===========================================================================
# TAB 1 — Full Research Pipeline
# ===========================================================================
with tab_research:
    st.subheader("Full Research Pipeline")
    st.markdown("Enter a topic to gather web sources, Wikipedia content, ArXiv papers, and generate a comprehensive AI analysis and report.")

    research_topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Large Language Models in Healthcare, Climate Change Mitigation, Quantum Computing",
        key="research_topic_input",
    )

    col_btn, col_space = st.columns([1, 3])
    with col_btn:
        run_research = st.button("🚀 Run Research", type="primary", use_container_width=True)

    if run_research:
        if not research_topic.strip():
            st.warning("Please enter a research topic.")
        else:
            with st.spinner(f"🔍 Researching **{research_topic}** — gathering sources and generating analysis..."):
                start_time = time.time()
                result = api_post("/api/research", {
                    "topic": research_topic,
                    "model_id": st.session_state.selected_model,
                    "include_web": use_web,
                    "include_wiki": use_wiki,
                    "include_arxiv": use_arxiv,
                })
                elapsed = round(time.time() - start_time, 1)

            if result.get("status") == "success":
                st.session_state.research_results = result
                st.success(f"✅ Research completed in {elapsed}s")

                # Metrics row
                mcol1, mcol2, mcol3, mcol4 = st.columns(4)
                with mcol1:
                    st.markdown(f'<div class="metric-card"><div class="metric-num">{result.get("sources_used", 0)}</div><div class="metric-label">Sources Used</div></div>', unsafe_allow_html=True)
                with mcol2:
                    web_count = len(result.get("sources", {}).get("web", []))
                    st.markdown(f'<div class="metric-card"><div class="metric-num">{web_count}</div><div class="metric-label">Web Results</div></div>', unsafe_allow_html=True)
                with mcol3:
                    arxiv_count = len(result.get("sources", {}).get("arxiv", []))
                    st.markdown(f'<div class="metric-card"><div class="metric-num">{arxiv_count}</div><div class="metric-label">Papers Found</div></div>', unsafe_allow_html=True)
                with mcol4:
                    st.markdown(f'<div class="metric-card"><div class="metric-num">{elapsed}s</div><div class="metric-label">Time Taken</div></div>', unsafe_allow_html=True)

                st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

                # Analysis & Report
                col_analysis, col_report = st.columns([1, 1], gap="medium")

                with col_analysis:
                    st.markdown("### 🧠 AI Analysis")
                    st.markdown(f'<div class="result-card">{result.get("analysis", "No analysis available.")}</div>', unsafe_allow_html=True)

                with col_report:
                    st.markdown("### 📋 Research Report")
                    st.markdown(f'<div class="result-card">{result.get("report", "No report generated.")}</div>', unsafe_allow_html=True)

                # Sources
                st.markdown("### 📚 Sources")
                sources_data = result.get("sources", {})

                # Web
                if sources_data.get("web"):
                    with st.expander(f"🌐 Web Results ({len(sources_data['web'])} found)", expanded=False):
                        for i, item in enumerate(sources_data["web"]):
                            st.markdown(f'<div class="result-card"><strong>{i+1}. {item.get("title","")}</strong><br><small><a href="{item.get("url","")}">{item.get("url","")[:60]}</a></small><p>{item.get("snippet","")}</p></div>', unsafe_allow_html=True)

                # Wikipedia
                wiki_data = sources_data.get("wikipedia", {})
                if wiki_data.get("summary"):
                    with st.expander("📖 Wikipedia", expanded=False):
                        st.markdown(f'<div class="wiki-card"><strong>{wiki_data.get("title","")}</strong><br><small><a href="{wiki_data.get("url","")}">{wiki_data.get("url","")}</a></small><p>{wiki_data.get("summary","")}</p></div>', unsafe_allow_html=True)

                # ArXiv
                if sources_data.get("arxiv"):
                    with st.expander(f"📄 ArXiv Papers ({len(sources_data['arxiv'])} found)", expanded=False):
                        for paper in sources_data["arxiv"]:
                            authors = ", ".join(paper.get("authors", [])[:3])
                            st.markdown(f'<div class="arxiv-card"><strong>{paper.get("title","")}</strong><br><small>Authors: {authors} · {paper.get("published","")}</small><p>{paper.get("summary","")[:400]}...</p><small><a href="{paper.get("url","")}">📎 ArXiv Link</a></small></div>', unsafe_allow_html=True)

                # Download report button
                st.markdown("---")
                report_text = f"Research Report: {research_topic}\n{'='*60}\n\nAnalysis:\n{result.get('analysis','')}\n\nReport:\n{result.get('report','')}"
                st.download_button(
                    "📥 Download Report",
                    data=report_text,
                    file_name=f"research_{research_topic.replace(' ', '_')[:30]}.txt",
                    mime="text/plain",
                )
            else:
                st.error(f"❌ Error: {result.get('message', 'Unknown error')}")


# ===========================================================================
# TAB 2 — Summarize
# ===========================================================================
with tab_summarize:
    st.subheader("Text Summarizer")
    st.markdown("Paste any text to get an AI-generated summary using IBM WatsonX.")

    sum_text = st.text_area(
        "Text to Summarize",
        placeholder="Paste your article, paper, or document here...",
        height=250,
        key="sum_text",
    )

    scol1, scol2 = st.columns([1, 1])
    with scol1:
        sum_style = st.selectbox("Summary style", ["concise", "detailed", "bullet", "academic"], key="sum_style_select")
    with scol2:
        sum_model = st.selectbox("Model", [
            "ibm/granite-13b-instruct-v2",
            "meta-llama/llama-3-70b-instruct",
        ], key="sum_model_select")

    if st.button("✨ Summarize", type="primary"):
        if not sum_text.strip():
            st.warning("Please enter some text.")
        else:
            with st.spinner("Generating summary..."):
                result = api_post("/api/summarize", {
                    "text": sum_text,
                    "style": sum_style,
                    "model_id": sum_model,
                })
            if result.get("status") == "success":
                st.markdown("### Summary")
                st.markdown(f'<div class="result-card">{result.get("summary", "")}</div>', unsafe_allow_html=True)
                st.caption(f"Model: `{result.get('model_id','')}` · Style: `{result.get('style','')}`")
            else:
                st.error(f"❌ {result.get('message')}")


# ===========================================================================
# TAB 3 — Ask AI
# ===========================================================================
with tab_ask:
    st.subheader("Ask the AI")
    st.markdown("Ask any research question. Optionally provide context to ground the answer.")

    question = st.text_input(
        "Your Question",
        placeholder="What are the main challenges in quantum error correction?",
        key="ask_question",
    )

    context = st.text_area(
        "Context (optional)",
        placeholder="Paste relevant text to provide context for a more grounded answer...",
        height=120,
        key="ask_context",
    )

    ask_model = st.selectbox("Model", [
        "ibm/granite-13b-instruct-v2",
        "meta-llama/llama-3-70b-instruct",
        "mistralai/mixtral-8x7b-instruct-v01",
    ], key="ask_model")

    if st.button("🤔 Get Answer", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Thinking..."):
                result = api_post("/api/ask", {
                    "question": question,
                    "context": context,
                    "model_id": ask_model,
                })
            if result.get("status") == "success":
                st.markdown("### Answer")
                st.markdown(f'<div class="result-card">{result.get("answer", "")}</div>', unsafe_allow_html=True)
                st.caption(f"Model: `{result.get('model_id','')}`")
            else:
                st.error(f"❌ {result.get('message')}")


# ===========================================================================
# TAB 4 — Chat
# ===========================================================================
with tab_chat:
    st.subheader("Research Chat")
    st.markdown("Have a multi-turn conversation with the AI research assistant.")

    # Display chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user">👤 <strong>You:</strong> {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai">🤖 <strong>Assistant:</strong> {msg["content"]}</div>', unsafe_allow_html=True)

    # Input
    chat_input = st.text_input("Type your message...", key="chat_input", placeholder="Ask anything about your research topic...")

    ccol1, ccol2 = st.columns([1, 5])
    with ccol1:
        send = st.button("Send ➤", type="primary", use_container_width=True)
    with ccol2:
        if st.button("🗑️ Clear Chat", use_container_width=False):
            st.session_state.chat_history = []
            st.rerun()

    if send and chat_input.strip():
        # Build context from history
        context_from_history = "\n".join([
            f"{'User' if m['role']=='user' else 'Assistant'}: {m['content']}"
            for m in st.session_state.chat_history[-6:]
        ])

        st.session_state.chat_history.append({"role": "user", "content": chat_input})

        with st.spinner("Thinking..."):
            result = api_post("/api/ask", {
                "question": chat_input,
                "context": context_from_history,
                "model_id": st.session_state.selected_model,
            })

        answer = result.get("answer", result.get("message", "An error occurred."))
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()


# ===========================================================================
# TAB 5 — URL Analyzer
# ===========================================================================
with tab_url:
    st.subheader("URL Content Analyzer")
    st.markdown("Enter any URL to extract and summarize its content using IBM WatsonX.")

    url_input = st.text_input(
        "URL",
        placeholder="https://example.com/article",
        key="url_input",
    )

    if st.button("🔗 Analyze URL", type="primary"):
        if not url_input.strip():
            st.warning("Please enter a URL.")
        else:
            with st.spinner(f"Fetching and analyzing {url_input}..."):
                result = api_post("/api/extract-url", {"url": url_input}, timeout=60)

            if result.get("status") == "success":
                st.success("✅ Content extracted and summarized!")

                ucol1, ucol2 = st.columns([1, 1])
                with ucol1:
                    st.markdown("### 📰 Extracted Content")
                    st.text_area("Raw text (first 3000 chars)", value=result.get("content", "")[:3000], height=300)

                with ucol2:
                    st.markdown("### 🤖 AI Summary")
                    st.markdown(f'<div class="result-card">{result.get("summary", "No summary available.")}</div>', unsafe_allow_html=True)
            else:
                st.error(f"❌ {result.get('message')}")


# ===========================================================================
# TAB 6 — About
# ===========================================================================
with tab_about:
    st.subheader("About Research Agent")

    acol1, acol2 = st.columns([2, 1])

    with acol1:
        st.markdown("""
### 🔬 What is Research Agent?

**Research Agent** is an AI-powered research assistant that combines:
- **IBM WatsonX AI** for intelligent text generation, summarization, and analysis
- **DuckDuckGo** for real-time web search
- **Wikipedia** for encyclopedic knowledge
- **ArXiv** for academic papers
- **Trafilatura / BeautifulSoup** for URL content extraction

---

### 🛠️ Architecture

| Layer | Technology |
|-------|-----------|
| AI Backend | IBM WatsonX AI (Granite, Llama, Mixtral) |
| API Server | Python Flask + Flask-CORS |
| Frontend | Streamlit |
| Web Search | DuckDuckGo Search |
| Academic | ArXiv API |
| Encyclopedia | Wikipedia API |
| Scraping | Trafilatura + BeautifulSoup4 |

---

### 🚀 Capabilities

- **Full Research Pipeline** — Gather multi-source data and generate AI reports
- **Summarization** — 4 styles: concise, detailed, bullet, academic
- **Q&A** — Context-aware question answering
- **Multi-turn Chat** — Conversational research assistant
- **URL Analysis** — Extract and summarize any webpage

---

### ⚙️ Configuration
        """)

        st.code(f"""
WATSONX_URL:        {Config.WATSONX_URL}
WATSONX_PROJECT_ID: {Config.WATSONX_PROJECT_ID}
DEFAULT_MODEL:      {Config.DEFAULT_MODEL}
FLASK_API_PORT:     {Config.FLASK_PORT}
STREAMLIT_PORT:     {Config.STREAMLIT_PORT}
        """, language="text")

    with acol2:
        st.markdown("### 📊 System Status")

        st.markdown(f'<div class="metric-card"><div class="metric-num">5</div><div class="metric-label">AI Models Available</div></div><br>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-card"><div class="metric-num">3</div><div class="metric-label">Data Sources</div></div><br>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-card"><div class="metric-num">6</div><div class="metric-label">API Endpoints</div></div><br>', unsafe_allow_html=True)

        st.markdown("### 🏷️ Model Tags")
        st.markdown('<span class="badge-blue">Granite 13B</span> <span class="badge-purple">Llama 3 70B</span> <span class="badge-green">Mixtral 8x7B</span>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("**Version:** 1.0.0")
        st.markdown("**Built with:** Flask + Streamlit")
        st.markdown("**AI:** IBM WatsonX")


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    '<p style="text-align:center; color:#57606a; font-size:0.8rem;">Research Agent v1.0.0 · Powered by IBM WatsonX AI · '
    f'{datetime.now().strftime("%Y")}</p>',
    unsafe_allow_html=True,
)
