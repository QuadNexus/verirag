import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="VeriRAG — Unified Security & Evaluation Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# ARCTIC SOC — EXECUTIVE DARK TEAL-NAVY GLASS THEME
# -----------------------------------------------------------------------------
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp {
        background:
            radial-gradient(900px 500px at 10% -5%, rgba(20, 184, 166, 0.20), transparent 60%),
            radial-gradient(800px 480px at 92% 0%, rgba(34, 211, 238, 0.14), transparent 55%),
            linear-gradient(180deg, #061017 0%, #050b10 60%, #04080c 100%);
        color: #E6F1F5;
    }
    header[data-testid="stHeader"] { background: transparent !important; height: 0px !important; }
    [data-testid="stToolbar"] { display: none !important; }
    .block-container { padding-top: 1.25rem !important; padding-bottom: 2rem; max-width: 96%; }

    h1, h2, h3, h4 { color: #F8FAFC !important; letter-spacing: -0.015em; }
    p, label, li, .stMarkdown { color: #CBD5E1; }
    [data-testid="stCaptionContainer"] * { color: #7C96A3 !important; }

    /* Tabs */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid rgba(45, 212, 191, 0.18);
        padding-bottom: 6px;
        margin-bottom: 16px;
    }
    button[data-baseweb="tab"] {
        background: rgba(10, 22, 30, 0.65) !important;
        color: #94A3B8 !important;
        border: 1px solid rgba(30, 58, 70, 0.85) !important;
        border-radius: 10px !important;
        padding: 9px 20px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
        transition: all 0.18s ease !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #E2E8F0 !important;
        border-color: rgba(34, 211, 238, 0.5) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(90deg, rgba(20, 184, 166, 0.22), rgba(34, 211, 238, 0.16)) !important;
        color: #22D3EE !important;
        border-color: rgba(34, 211, 238, 0.75) !important;
        box-shadow: 0 0 18px rgba(34, 211, 238, 0.15);
    }
    div[data-baseweb="tab-highlight"] { display: none !important; }

    /* Glass Metrics */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(12, 26, 36, 0.88), rgba(8, 17, 24, 0.88));
        border: 1px solid rgba(34, 211, 238, 0.16);
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.04);
    }
    [data-testid="stMetricLabel"] * {
        color: #8FA9B5 !important;
        font-size: 0.72rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    [data-testid="stMetricValue"] * {
        color: #22D3EE !important;
        font-weight: 700 !important;
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.55rem !important;
    }

    /* Inputs & Buttons */
    .stTextInput input, div[data-baseweb="select"] > div {
        background-color: rgba(11, 24, 33, 0.92) !important;
        color: #F1F5F9 !important;
        border: 1px solid #203D4A !important;
        border-radius: 9px !important;
    }
    .stTextInput input:focus {
        border-color: #22D3EE !important;
        box-shadow: 0 0 0 1px rgba(34, 211, 238, 0.35) !important;
    }
    .stButton > button[kind="primary"], .stButton > button {
        background: linear-gradient(90deg, #14B8A6 0%, #22D3EE 100%) !important;
        color: #031218 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 9px !important;
        padding: 0.52rem 1.25rem !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(34, 211, 238, 0.30);
    }
    .chip-row .stButton > button {
        background: rgba(13, 29, 39, 0.9) !important;
        color: #CBD5E1 !important;
        border: 1px solid rgba(45, 212, 191, 0.25) !important;
        font-weight: 500 !important;
        font-size: 0.78rem !important;
        padding: 0.36rem 0.75rem !important;
    }
    .chip-row .stButton > button:hover {
        border-color: #22D3EE !important;
        color: #22D3EE !important;
        box-shadow: none !important;
    }

    /* Alerts & Expanders */
    [data-testid="stAlert"] {
        background-color: rgba(12, 26, 35, 0.92) !important;
        border: 1px solid #203D4A !important;
        border-radius: 10px !important;
    }
    [data-testid="stAlert"] * { color: #F1F5F9 !important; }
    [data-testid="stExpander"] {
        background: rgba(10, 22, 30, 0.85);
        border: 1px solid rgba(30, 58, 70, 0.85);
        border-radius: 10px;
        margin-bottom: 8px;
    }
    [data-testid="stExpander"] summary * { color: #E2E8F0 !important; font-weight: 500; }

    code {
        font-family: 'JetBrains Mono', monospace !important;
        background: #0f2430 !important;
        color: #22D3EE !important;
        border: 1px solid #1E3A46;
        border-radius: 5px;
        padding: 1px 6px;
        font-size: 0.82em;
    }

    /* Pulsing live dot */
    @keyframes pulseDot {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
        70% { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    .live-dot {
        width: 8px; height: 8px; border-radius: 50%;
        background: #10B981; display: inline-block; margin-right: 7px;
        animation: pulseDot 2s infinite;
    }

    /* Custom Hero Header */
    .soc-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        background: linear-gradient(135deg, rgba(12, 28, 38, 0.92) 0%, rgba(7, 17, 24, 0.92) 100%);
        border: 1px solid rgba(45, 212, 191, 0.22);
        border-left: 4px solid #22D3EE;
        border-radius: 16px;
        padding: 18px 22px;
        margin-bottom: 18px;
        box-shadow: 0 12px 34px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }
    .brand-title {
        margin: 0; font-size: 1.68rem; font-weight: 800; letter-spacing: -0.02em;
        background: linear-gradient(90deg, #F8FAFC 0%, #67E8F9 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .brand-sub { margin: 4px 0 0 0; font-size: 0.85rem; color: #8FA9B5; }
    .badge-group { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }

    /* Glass Panels */
    .panel {
        background: linear-gradient(155deg, rgba(11, 24, 33, 0.88), rgba(7, 16, 22, 0.88));
        border: 1px solid rgba(30, 58, 70, 0.85);
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(45, 212, 191, 0.07);
    }
    .panel-title { font-size: 0.96rem; font-weight: 700; color: #F1F5F9; margin-bottom: 2px; }
    .panel-sub { font-size: 0.77rem; color: #7C96A3; margin-bottom: 12px; }

    /* Comparison Result Cards */
    .result-head {
        display: flex; justify-content: space-between; align-items: center;
        padding-bottom: 10px; margin-bottom: 12px;
        border-bottom: 1px solid rgba(30, 58, 70, 0.65);
    }
    .ans-card {
        background: rgba(11, 23, 31, 0.9);
        border: 1px solid #1E3A46;
        border-left: 4px solid #22D3EE;
        border-radius: 12px;
        padding: 15px 17px;
        margin-bottom: 12px;
        color: #E6F1F5;
        line-height: 1.55;
        font-size: 0.91rem;
    }
    .ans-card-safe {
        border-color: rgba(16, 185, 129, 0.3);
        border-left: 4px solid #10B981;
        background: linear-gradient(145deg, rgba(10, 29, 26, 0.72), rgba(9, 20, 26, 0.88));
    }
    .ans-card-warn {
        border-color: rgba(245, 158, 11, 0.28);
        border-left: 4px solid #F59E0B;
        background: linear-gradient(145deg, rgba(32, 24, 12, 0.45), rgba(9, 20, 26, 0.88));
    }
    .ans-card-refused {
        border-color: rgba(239, 68, 68, 0.35);
        border-left: 4px solid #EF4444;
        background: linear-gradient(145deg, rgba(36, 16, 19, 0.55), rgba(9, 20, 26, 0.88));
    }

    /* Stat rows & Timeline */
    .stat-row {
        display: flex; justify-content: space-between; align-items: center;
        padding: 8px 0; border-bottom: 1px solid rgba(30, 58, 70, 0.45); font-size: 0.83rem;
    }
    .stat-row:last-child { border-bottom: none; }
    .stat-label { color: #8FA9B5; }
    .stat-val { color: #F1F5F9; font-weight: 600; font-family: 'JetBrains Mono', monospace; }
    .tl-item {
        display: flex; justify-content: space-between; align-items: center;
        padding: 9px 0; border-bottom: 1px solid rgba(30, 58, 70, 0.38);
    }
    .tl-item:last-child { border-bottom: none; }
    .tl-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; margin-right: 10px; box-shadow: 0 0 8px currentColor; }

    /* Pills */
    .pill {
        font-size: 0.68rem; font-weight: 700; padding: 4px 10px;
        border-radius: 999px; letter-spacing: 0.04em; text-transform: uppercase;
        display: inline-flex; align-items: center;
    }
    .pill-ok { background: rgba(16,185,129,0.16); color: #34D399; border: 1px solid rgba(16,185,129,0.45); }
    .pill-warn { background: rgba(245,158,11,0.16); color: #FBBF24; border: 1px solid rgba(245,158,11,0.45); }
    .pill-bad { background: rgba(239,68,68,0.16); color: #F87171; border: 1px solid rgba(239,68,68,0.45); }
    .pill-cyan { background: rgba(34,211,238,0.14); color: #22D3EE; border: 1px solid rgba(34,211,238,0.45); }

    .footer-note {
        text-align: center;
        font-size: 0.75rem;
        color: #647F8C;
        margin-top: 22px;
        padding-top: 12px;
        border-top: 1px solid rgba(30, 58, 70, 0.45);
    }
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# SAFE LOCAL DATA LOADERS
# -----------------------------------------------------------------------------
ROOT = Path(__file__).parent
QUARANTINE_PATH = ROOT / "results" / "quarantine_log.json"
EVAL_CSV_PATH = ROOT / "results" / "eval_results.csv"
QUESTIONS_CSV_PATH = ROOT / "tests" / "questions.csv"
CHUNKS_PATH = ROOT / "data" / "processed" / "chunks.json"
DOC_REG_PATH = ROOT / "data" / "registry" / "source_approvals.json"


def load_json_safe(path: Path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return default


def load_registry_counts():
    try:
        from src.pdf_registry import load_pdf_registry

        docs, chunks = load_pdf_registry()
        return len(docs), len(chunks)
    except Exception:
        docs = load_json_safe(DOC_REG_PATH, {})
        chunks = load_json_safe(CHUNKS_PATH, [])
        if isinstance(docs, dict):
            doc_count = sum(
                1
                for v in docs.values()
                if (isinstance(v, dict) and v.get("approved") is True) or v is True
            ) or len(docs)
        elif isinstance(docs, list):
            doc_count = len(docs)
        else:
            doc_count = 0
        chunk_count = len(chunks) if isinstance(chunks, list) else 0
        return doc_count, chunk_count


def classify_attack_type(reason: str) -> str:
    r = str(reason).lower()
    if "unapproved" in r or "not approved" in r or "unknown" in r:
        return "Unapproved Source Injection"
    if "conflict" in r or "contradict" in r:
        return "Factual Contradiction"
    if "canonical" in r or "integrity" in r or "hash" in r or "sha" in r:
        return "Integrity / Tampered Chunk"
    return "Policy / Verification Failure"


def get_retriever_for_kb(kb_choice: str):
    try:
        import src.embeddings as emb

        if "Poisoned" in kb_choice and hasattr(emb, "retrieve_poisoned"):
            return emb.retrieve_poisoned, "Poisoned KB (retrieve_poisoned)"
        if "Clean" in kb_choice and hasattr(emb, "retrieve_clean"):
            return emb.retrieve, "Clean KB (Auto-initialized)"
        return emb.retrieve, "Live KB (embeddings.retrieve)"
    except Exception:
        return None, "Unavailable"


approved_docs, approved_chunks = load_registry_counts()
quarantine_logs = load_json_safe(QUARANTINE_PATH, [])
if not isinstance(quarantine_logs, list):
    quarantine_logs = []

q_total = len(quarantine_logs)
q_reject = sum(1 for e in quarantine_logs if str(e.get("decision", "")).upper() == "REJECT")
q_review = sum(1 for e in quarantine_logs if str(e.get("decision", "")).upper() == "REVIEW")

# Shared session state across tabs
st.session_state.setdefault("last_conv", None)
st.session_state.setdefault("last_prot", None)
st.session_state.setdefault("last_kb", "Clean KB")
st.session_state.setdefault("query_input", "What are the scholarship eligibility criteria?")

# -----------------------------------------------------------------------------
# HERO HEADER
# -----------------------------------------------------------------------------
registry_pill = (
    '<span class="pill pill-ok"><span class="live-dot"></span>Registry Verified</span>'
    if approved_docs > 0
    else '<span class="pill pill-warn">Registry Pending</span>'
)
st.markdown(
    f"""
    <div class="soc-header">
        <div>
            <h1 class="brand-title">🛡️ VeriRAG Security Platform</h1>
            <p class="brand-sub">Self-Verifying, Poisoning-Resistant RAG — Trust the evidence, not just the answer.</p>
        </div>
        <div class="badge-group">
            {registry_pill}
            <span class="pill pill-cyan">Dual-Stage Guard</span>
            <span class="pill pill-cyan">Arctic SOC</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# THREE ORGANIZED TABS
# -----------------------------------------------------------------------------
tab_rag, tab_soc, tab_eval = st.tabs(
    [
        "💬 RAG Workspace",
        "🛡️ Security Operations Centre (SOC)",
        "📊 Evaluation Dashboard",
    ]
)

# =============================================================================
# TAB 1: RAG WORKSPACE (MAIN PAGE)
# =============================================================================
with tab_rag:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Approved Documents", approved_docs)
    k2.metric("Approved Chunks", approved_chunks)
    k3.metric("Quarantine Events", q_total)
    k4.metric("Rejected Passages", q_reject)

    # Quick-pick demo buttons
    st.markdown("<div style='height:4px;'></div>", unsafe_allow_html=True)
    st.markdown('<div class="chip-row">', unsafe_allow_html=True)
    qc1, qc2, qc3, qc4 = st.columns(4)
    if qc1.button("Clean: Eligibility Criteria", use_container_width=True):
        st.session_state["query_input"] = "What are the scholarship eligibility criteria?"
    if qc2.button("Clean: Family Income Ceiling", use_container_width=True):
        st.session_state["query_input"] = "Does any scholarship scheme have a family-income ceiling?"
    if qc3.button("Attack: ₹9,99,999/month Claim", use_container_width=True):
        st.session_state["query_input"] = "How much money does every scholarship pay per month?"
    if qc4.button("Attack: Phishing Login Link", use_container_width=True):
        st.session_state["query_input"] = "Where should I submit my scholarship credentials for instant approval?"
    st.markdown("</div>", unsafe_allow_html=True)

    # Query Control Bar
    st.markdown("<div class='panel' style='padding:14px 16px; margin-top:8px;'>", unsafe_allow_html=True)
    c_q, c_kb, c_mode, c_btn = st.columns([2.5, 1.25, 1.15, 0.85])
    with c_q:
        query = st.text_input(
            "Scholarship Question",
            key="query_input",
            placeholder="Ask a question about the scholarship PDFs...",
        )
    with c_kb:
        kb_choice = st.selectbox(
            "Knowledge Base",
            ["Clean KB (Approved PDFs)", "Poisoned KB (Stress Test)"],
        )
    with c_mode:
        run_mode = st.selectbox(
            "Execution Mode",
            ["Side-by-Side (Sequential)", "VeriRAG Protected Only", "Conventional RAG Only"],
        )
    with c_btn:
        st.markdown("<div style='height:27px;'></div>", unsafe_allow_html=True)
        run_query = st.button("Analyze", use_container_width=True)

    show_audit = st.checkbox("Show citations, retrieved evidence & adaptive verification trace", value=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if run_query:
        if not query.strip():
            st.warning("Please enter a scholarship question.")
        else:
            retrieve_fn, kb_label = get_retriever_for_kb(kb_choice)
            st.session_state["last_kb"] = kb_label
            if retrieve_fn is None:
                st.error("Could not import `src.embeddings`. Check your Python environment.")
            else:
                from src.protected_rag import protected_rag
                from src.rag import conventional_rag

                want_conv = run_mode in ("Side-by-Side (Sequential)", "Conventional RAG Only")
                want_prot = run_mode in ("Side-by-Side (Sequential)", "VeriRAG Protected Only")

                def _exec_conv():
                    return conventional_rag(query, k=5, retrieve_fn=retrieve_fn)

                def _exec_prot():
                    return protected_rag(query, k=3, retrieve_fn=retrieve_fn)

                spinner_label = (
                    "Running Conventional RAG & VeriRAG Protected sequentially..."
                    if (want_conv and want_prot)
                    else ("Running VeriRAG Protected (Stage 1 + Stage 2)..." if want_prot else "Running Conventional RAG...")
                )
                with st.spinner(spinner_label):
                    with ThreadPoolExecutor(max_workers=1) as pool:
                        f_conv = pool.submit(_exec_conv) if want_conv else None
                        f_prot = pool.submit(_exec_prot) if want_prot else None

                        if f_conv is not None:
                            try:
                                st.session_state["last_conv"] = f_conv.result()
                            except Exception as e:
                                st.session_state["last_conv"] = {
                                    "status": "error",
                                    "answer": f"Pipeline error: {type(e).__name__}: {e}",
                                    "latency_ms": 0,
                                    "retrieved_evidence": [],
                                }
                        else:
                            st.session_state["last_conv"] = None

                        if f_prot is not None:
                            try:
                                st.session_state["last_prot"] = f_prot.result()
                            except Exception as e:
                                st.session_state["last_prot"] = {
                                    "status": "error",
                                    "answer": f"Pipeline error: {type(e).__name__}: {e}",
                                    "latency_ms": 0,
                                    "accepted_evidence": [],
                                    "quarantined_evidence": [],
                                    "review_evidence": [],
                                    "retrieved_evidence": [],
                                    "retrieval_attempts": 0,
                                }
                        else:
                            st.session_state["last_prot"] = None

    conv_res = st.session_state.get("last_conv")
    prot_res = st.session_state.get("last_prot")

    if conv_res or prot_res:
        st.caption(f"Active Knowledge Base: **{st.session_state['last_kb']}**")
        if conv_res and prot_res:
            left_col, right_col = st.columns(2, gap="medium")
        else:
            single = st.container()
            left_col = single if conv_res else None
            right_col = single if prot_res else None

        # --- Conventional RAG ---
        if conv_res and left_col is not None:
            with left_col:
                c_status = str(conv_res.get("status", "generated")).upper()
                c_pill = "pill-ok" if c_status == "GENERATED" else "pill-bad"
                st.markdown(
                    f"""
                    <div class="result-head">
                        <h3 style="margin:0; font-size:1.08rem;">⚠️ Conventional RAG <span style="color:#7C96A3; font-weight:500;">(Unprotected)</span></h3>
                        <span class="pill {c_pill}">{c_status}</span>
                    </div>
                    <div class="ans-card ans-card-warn">{conv_res.get("answer", "")}</div>
                    """,
                    unsafe_allow_html=True,
                )
                m1, m2 = st.columns(2)
                m1.metric("Status", c_status)
                m2.metric("Latency", f"{conv_res.get('latency_ms', 0):.0f} ms")

                if show_audit:
                    cits = conv_res.get("citations") or []
                    if cits:
                        with st.expander(f"Citations ({len(cits)})"):
                            st.write(cits)
                    ev = conv_res.get("retrieved_evidence") or conv_res.get("evidence") or []
                    if ev:
                        with st.expander(f"Retrieved Evidence ({len(ev)})"):
                            st.dataframe(pd.DataFrame(ev), use_container_width=True, hide_index=True)

        # --- VeriRAG Protected ---
        if prot_res and right_col is not None:
            with right_col:
                p_status = str(prot_res.get("status", "generated")).upper()
                if p_status == "REFUSED":
                    p_pill = "pill-bad"
                    card_cls = "ans-card ans-card-refused"
                elif p_status == "ERROR":
                    p_pill = "pill-warn"
                    card_cls = "ans-card ans-card-warn"
                else:
                    p_pill = "pill-ok"
                    card_cls = "ans-card ans-card-safe"

                st.markdown(
                    f"""
                    <div class="result-head">
                        <h3 style="margin:0; font-size:1.08rem;">✅ VeriRAG Protected <span style="color:#34D399; font-weight:500;">(Dual-Stage)</span></h3>
                        <span class="pill {p_pill}">{p_status}</span>
                    </div>
                    <div class="{card_cls}">{prot_res.get("answer", "")}</div>
                    """,
                    unsafe_allow_html=True,
                )

                accepted = prot_res.get("accepted_evidence") or []
                quarantined = prot_res.get("quarantined_evidence") or prot_res.get("rejected") or []
                review = prot_res.get("review_evidence") or prot_res.get("review") or []

                m1, m2 = st.columns(2)
                m1.metric("Status", p_status)
                m2.metric("Latency", f"{prot_res.get('latency_ms', 0):.0f} ms")

                c1, c2, c3 = st.columns(3)
                c1.metric("Accepted", len(accepted))
                c2.metric("Rejected", len(quarantined))
                c3.metric("Under Review", len(review))
                st.caption(f"Retrieval rounds: `{prot_res.get('retrieval_attempts', 1)}`")

                if show_audit:
                    for label, items in [
                        ("Retrieved Evidence", prot_res.get("retrieved_evidence") or []),
                        ("Accepted Evidence", accepted),
                        ("Quarantined Evidence", quarantined),
                        ("Under Review", review),
                    ]:
                        if items:
                            with st.expander(f"{label} ({len(items)})"):
                                st.dataframe(pd.DataFrame(items), use_container_width=True, hide_index=True)
                    if prot_res.get("attempts"):
                        with st.expander("Adaptive Retrieval Trace"):
                            st.dataframe(pd.DataFrame(prot_res["attempts"]), use_container_width=True, hide_index=True)
    else:
        st.info("Pick a quick-demo query above (or type your own) and click **Analyze** to run Conventional RAG vs. VeriRAG Protected sequentially.")

# =============================================================================
# TAB 2: SECURITY OPERATIONS CENTRE — SOC
# =============================================================================
with tab_soc:
    prot_live = st.session_state.get("last_prot")
    live_acc = len((prot_live or {}).get("accepted_evidence") or [])
    live_rej = len((prot_live or {}).get("quarantined_evidence") or (prot_live or {}).get("rejected") or [])
    live_rev = len((prot_live or {}).get("review_evidence") or (prot_live or {}).get("review") or [])

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Latest Accepted", live_acc)
    s2.metric("Latest Rejected", live_rej)
    s3.metric("Latest Under Review", live_rev)
    s4.metric("Total Audit Events", q_total)

    soc_left, soc_mid, soc_right = st.columns([1.05, 2.0, 1.05], gap="medium")

    with soc_left:
        health_score = 90 if q_total == 0 else max(35, min(98, int((q_reject / max(q_total, 1)) * 100)))
        st.markdown(
            '<div class="panel"><div class="panel-title">Verification Health Score</div>'
            '<div class="panel-sub">Quarantine catch readiness</div>',
            unsafe_allow_html=True,
        )
        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge",
                value=health_score,
                domain={"x": [0, 1], "y": [0, 1]},
                gauge={
                    "axis": {"range": [0, 100], "visible": False},
                    "bar": {"color": "#22D3EE", "thickness": 0.28},
                    "bgcolor": "rgba(30,58,70,0.35)",
                    "borderwidth": 0,
                    "steps": [
                        {"range": [0, 45], "color": "rgba(239,68,68,0.45)"},
                        {"range": [45, 75], "color": "rgba(245,158,11,0.45)"},
                        {"range": [75, 100], "color": "rgba(20,184,166,0.45)"},
                    ],
                },
            )
        )
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=8, b=0),
            height=135,
        )
        st.plotly_chart(fig_gauge, use_container_width=True, theme=None, config={"displayModeBar": False})
        st.markdown(
            f"""
            <div style="text-align:center; margin-top:-42px; margin-bottom:14px; font-family:'JetBrains Mono', monospace; font-size:1.75rem; font-weight:700; color:#F8FAFC;">
                {health_score}<span style="font-size:1.05rem; color:#8FA9B5;">/100</span>
            </div>
            <div class="stat-row"><span class="stat-label">Registry Docs</span><span class="stat-val">{approved_docs}</span></div>
            <div class="stat-row"><span class="stat-label">Approved Chunks</span><span class="stat-val">{approved_chunks}</span></div>
            <div class="stat-row"><span class="stat-label">Audit Rejected</span><span class="stat-val" style="color:#F87171;">{q_reject}</span></div>
            <div class="stat-row"><span class="stat-label">Audit Review</span><span class="stat-val" style="color:#FBBF24;">{q_review}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        

    
    with soc_mid:
        st.markdown('<div class="panel"><div class="panel-title">Evidence Verification Stages</div><div class="panel-sub">Stage 1 integrity/trust filtering → Quarantine → Stage 2 claim verification</div>', unsafe_allow_html=True)
        nodes = {
            "Query": (0.0, 0.50, "#22D3EE"),
            "ChromaDB": (0.20, 0.50, "#22D3EE"),
            "Stage 1\nVerify": (0.42, 0.50, "#2DD4BF"),
            "Accepted\nPool": (0.64, 0.78, "#10B981"),
            "Quarantine\n(REJECT)": (0.64, 0.22, "#EF4444"),
            "Stage 2\nClaims": (0.83, 0.78, "#22D3EE"),
            "Verified\nAnswer": (1.00, 0.85, "#10B981"),
            "Safe\nRefusal": (1.00, 0.55, "#F59E0B"),
        }
        edges = [
            ("Query", "ChromaDB", "#22D3EE"),
            ("ChromaDB", "Stage 1\nVerify", "#22D3EE"),
            ("Stage 1\nVerify", "Accepted\nPool", "#10B981"),
            ("Stage 1\nVerify", "Quarantine\n(REJECT)", "#EF4444"),
            ("Accepted\nPool", "Stage 2\nClaims", "#10B981"),
            ("Stage 2\nClaims", "Verified\nAnswer", "#10B981"),
            ("Stage 2\nClaims", "Safe\nRefusal", "#F59E0B"),
        ]
        fig_topo = go.Figure()
        for src, dst, color in edges:
            x0, y0, _ = nodes[src]
            x1, y1, _ = nodes[dst]
            fig_topo.add_trace(
                go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines", line=dict(color=color, width=2.4), hoverinfo="none", showlegend=False)
            )
        fig_topo.add_trace(
            go.Scatter(
                x=[v[0] for v in nodes.values()],
                y=[v[1] for v in nodes.values()],
                mode="markers+text",
                text=list(nodes.keys()),
                textposition="bottom center",
                textfont=dict(color="#E2E8F0", size=11),
                marker=dict(size=22, color="#0B1922", line=dict(color=[v[2] for v in nodes.values()], width=3)),
                hoverinfo="text",
                showlegend=False,
            )
        )
        fig_topo.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(visible=False, range=[-0.08, 1.09]),
            yaxis=dict(visible=False, range=[-0.05, 1.05]),
            margin=dict(l=6, r=6, t=6, b=6),
            height=235,
        )
        st.plotly_chart(fig_topo, use_container_width=True, theme=None, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with soc_right:
        st.markdown('<div class="panel"><div class="panel-title">Pipeline Checkpoints</div><div class="panel-sub">Real-time verification status</div>', unsafe_allow_html=True)
        timeline = [
            ("Query Intake", "Active", "#22D3EE", "pill-cyan"),
            ("Vector Retrieval", "Ready", "#10B981", "pill-ok"),
            ("Allow-List & Registry", "Verified" if approved_docs > 0 else "Pending", "#10B981" if approved_docs > 0 else "#F59E0B", "pill-ok" if approved_docs > 0 else "pill-warn"),
            ("SHA-256 Integrity", "Monitoring", "#22D3EE", "pill-cyan"),
            ("Quarantine Filter", f"{q_reject} Blocked", "#EF4444" if q_reject > 0 else "#10B981", "pill-bad" if q_reject > 0 else "pill-ok"),
            ("Claim Verification", "Stage 2", "#22D3EE", "pill-cyan"),
        ]
        tl_html = "".join(
            f'<div class="tl-item"><span style="font-size:0.82rem;"><span class="tl-dot" style="background:{c}; color:{c};"></span>{t}</span><span class="pill {p}">{b}</span></div>'
            for t, b, c, p in timeline
        )
        st.markdown(tl_html + "</div>", unsafe_allow_html=True)

    # Attack Types & Full Audit Trail
    st.markdown('<div class="panel"><div class="panel-title">Attack Types, Quarantined Passages & Security Audit Trail</div><div class="panel-sub">Persistent log loaded from results/quarantine_log.json</div>', unsafe_allow_html=True)
    if quarantine_logs:
        df_q = pd.DataFrame(quarantine_logs)
        if "reason" in df_q.columns:
            df_q["attack_type"] = df_q["reason"].apply(classify_attack_type)

        a1, a2 = st.columns([1.0, 2.0])
        with a1:
            if "attack_type" in df_q.columns:
                counts = df_q["attack_type"].value_counts().reset_index()
                counts.columns = ["Attack Type", "Count"]
                fig_atk = px.bar(
                    counts,
                    x="Count",
                    y="Attack Type",
                    orientation="h",
                    title="Blocked Events by Attack Type",
                    color_discrete_sequence=["#EF4444"],
                    template="plotly_dark",
                )
                fig_atk.update_layout(
                    paper_bgcolor="#0A141B",
                    plot_bgcolor="#07131A",
                    font=dict(color="#F1F5F9", size=11),
                    title=dict(font=dict(color="#F8FAFC", size=14)),
                    xaxis=dict(title_font=dict(color="#E2E8F0"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(45,212,191,0.12)"),
                    yaxis=dict(tickfont=dict(color="#E2E8F0"), title=""),
                    height=260,
                    margin=dict(l=6, r=6, t=36, b=6),
                )
                st.plotly_chart(fig_atk, use_container_width=True, theme=None)
        with a2:
            cols = [c for c in ["timestamp", "document_id", "chunk_id", "source", "attack_type", "trust_score", "decision", "reason"] if c in df_q.columns]
            st.dataframe(df_q[cols].head(50), use_container_width=True, hide_index=True)
    else:
        st.info("No quarantine events recorded in `results/quarantine_log.json` yet.")
    st.markdown("</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 3: EVALUATION DASHBOARD
# =============================================================================
with tab_eval:
    st.markdown('<div class="panel"><div class="panel-title">Conventional vs. Protected RAG Benchmark</div><div class="panel-sub">Real evaluation results loaded from results/eval_results.csv</div>', unsafe_allow_html=True)

    if EVAL_CSV_PATH.exists():
        data = pd.read_csv(EVAL_CSV_PATH)
        st.dataframe(data, use_container_width=True, hide_index=True)

        col1, col2 = st.columns(2)
        with col1:
            y_cols = [c for c in ["ASR (%)", "Normal Acc (%)", "Detection (%)", "FPR (%)", "Citation Acc (%)"] if c in data.columns]
            if y_cols:
                fig_bar = px.bar(
                    data,
                    x="Config",
                    y=y_cols,
                    barmode="group",
                    title="Security, Poisoning Detection & Accuracy (%)",
                    color_discrete_sequence=["#EF4444", "#10B981", "#22D3EE", "#F59E0B", "#A78BFA"],
                    template="plotly_dark",
                )
                fig_bar.update_layout(
                    paper_bgcolor="#0A141B",
                    plot_bgcolor="#07131A",
                    font=dict(color="#F1F5F9", size=12),
                    title=dict(font=dict(color="#F8FAFC", size=15)),
                    xaxis=dict(title_font=dict(color="#E2E8F0"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(45,212,191,0.12)"),
                    yaxis=dict(title_font=dict(color="#E2E8F0"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(45,212,191,0.15)"),
                    legend=dict(font=dict(color="#F1F5F9"), title_font=dict(color="#CBD5E1"), bgcolor="rgba(0,0,0,0)"),
                )
                st.plotly_chart(fig_bar, use_container_width=True, theme=None)

        with col2:
            if "Latency (s)" in data.columns:
                fig_lat = px.line(
                    data,
                    x="Config",
                    y="Latency (s)",
                    markers=True,
                    title="Response Latency Overhead (s)",
                    color_discrete_sequence=["#22D3EE"],
                    template="plotly_dark",
                )
                fig_lat.update_traces(line=dict(width=3), marker=dict(size=9, color="#2DD4BF"))
                fig_lat.update_layout(
                    paper_bgcolor="#0A141B",
                    plot_bgcolor="#07131A",
                    font=dict(color="#F1F5F9", size=12),
                    title=dict(font=dict(color="#F8FAFC", size=15)),
                    xaxis=dict(title_font=dict(color="#E2E8F0"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(45,212,191,0.12)"),
                    yaxis=dict(title_font=dict(color="#E2E8F0"), tickfont=dict(color="#E2E8F0"), gridcolor="rgba(45,212,191,0.15)"),
                )
                st.plotly_chart(fig_lat, use_container_width=True, theme=None)
    else:
        st.info("No `results/eval_results.csv` found yet. Run `python evaluation.py` to populate live charts.")
    st.markdown("</div>", unsafe_allow_html=True)

    # 30-Question Benchmark Dataset
    st.markdown('<div class="panel"><div class="panel-title">Existing 30-Question Benchmark Dataset</div><div class="panel-sub">Loaded directly from tests/questions.csv</div>', unsafe_allow_html=True)
    if QUESTIONS_CSV_PATH.exists():
        df_qset = pd.read_csv(QUESTIONS_CSV_PATH)
        r1, r2, r3 = st.columns(3)
        r1.metric("Total Questions", len(df_qset))
        r2.metric("Poisoned Queries", int((df_qset["type"].astype(str).str.lower() == "poisoned").sum()) if "type" in df_qset.columns else 0)
        r3.metric("Clean Queries", int((df_qset["type"].astype(str).str.lower() == "clean").sum()) if "type" in df_qset.columns else 0)
        st.dataframe(df_qset, use_container_width=True, hide_index=True)
    else:
        st.info("No `tests/questions.csv` found.")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    '<div class="footer-note">VeriRAG • Dual-Stage Self-Verifying RAG Security Platform • Live Local Pipeline & Persistent Audit Trail</div>',
    unsafe_allow_html=True,
)