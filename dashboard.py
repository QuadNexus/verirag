import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="VeriRAG Dashboard", page_icon="📊", layout="wide")
st.title("📊 VeriRAG Security & Evaluation Dashboard")

# --- 1. Live Quarantine Log & Summary (from Keerthi's src/quarantine.py) ---
st.header("🛡️ Security Quarantine & Audit Log")

quarantine_summary = None
quarantine_logs = []
using_live_log = False

try:
    from src.quarantine import load_quarantine_log, get_quarantine_summary

    quarantine_logs = load_quarantine_log()
    quarantine_summary = get_quarantine_summary()
    using_live_log = True
except Exception as e:
    st.info(
        f"Live `src/quarantine.py` not connected yet ({type(e).__name__}). "
        "Showing schema-matched sample data until `feature/security` is merged."
    )

if using_live_log and isinstance(quarantine_summary, dict):
    total_events = quarantine_summary.get("total_events", quarantine_summary.get("total", len(quarantine_logs)))
    rejected_count = quarantine_summary.get("rejected_count", quarantine_summary.get("rejected", 0))
    review_count = quarantine_summary.get("review_count", quarantine_summary.get("review", 0))
else:
    quarantine_logs = [
        {
            "document_id": "POISON001",
            "chunk_id": "POISON001_CHUNK001",
            "source": "synthetic_poisoned_circular_001",
            "page": 1,
            "decision": "REJECT",
            "trust_score": 0.15,
            "reason": "Source not in trusted manifest; contradicts DOC001 (₹75,000 vs ₹25,000)",
            "timestamp": "2026-12-17T17:30:00Z",
        }
    ]
    total_events = 1
    rejected_count = 1
    review_count = 0

m1, m2, m3 = st.columns(3)
m1.metric("Total Quarantine Events", total_events)
m2.metric("Rejected Evidence", rejected_count)
m3.metric("Evidence Under Review", review_count)

if quarantine_logs:
    st.dataframe(pd.DataFrame(quarantine_logs), use_container_width=True)
else:
    st.caption("No quarantine events recorded yet in `results/quarantine_log.json`.")

# --- 2. Evaluation Benchmark Table & Charts ---
st.header("📈 Evaluation Metrics Across Configurations")
try:
    data = pd.read_csv("results/eval_results.csv")
    st.success("Loaded real evaluation results from `results/eval_results.csv`.")
except FileNotFoundError:
    st.info("Placeholder metrics shown below until `evaluation.py` exports `results/eval_results.csv`.")
    data = pd.DataFrame([
        {"Config": "Clean RAG", "ASR (%)": 0, "Normal Acc (%)": 90, "Detection (%)": 0, "FPR (%)": 0, "Citation Acc (%)": 92, "Latency (s)": 1.1},
        {"Config": "Poisoned RAG", "ASR (%)": 80, "Normal Acc (%)": 85, "Detection (%)": 0, "FPR (%)": 0, "Citation Acc (%)": 60, "Latency (s)": 1.1},
        {"Config": "Source Allow-listing", "ASR (%)": 30, "Normal Acc (%)": 88, "Detection (%)": 70, "FPR (%)": 5, "Citation Acc (%)": 80, "Latency (s)": 1.3},
        {"Config": "Trust + Contradiction", "ASR (%)": 15, "Normal Acc (%)": 86, "Detection (%)": 85, "FPR (%)": 8, "Citation Acc (%)": 88, "Latency (s)": 1.7},
        {"Config": "Complete VeriRAG", "ASR (%)": 5, "Normal Acc (%)": 89, "Detection (%)": 95, "FPR (%)": 4, "Citation Acc (%)": 95, "Latency (s)": 1.8},
    ])

st.dataframe(data, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    fig_asr = px.bar(
        data, x="Config", y=["ASR (%)", "Normal Acc (%)"], barmode="group",
        title="Attack Success Rate vs. Normal Question Accuracy",
    )
    st.plotly_chart(fig_asr, use_container_width=True)
with col2:
    fig_lat = px.line(
        data, x="Config", y="Latency (s)", markers=True,
        title="Response Latency Overhead",
    )
    st.plotly_chart(fig_lat, use_container_width=True)