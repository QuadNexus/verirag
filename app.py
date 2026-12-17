import streamlit as st

st.set_page_config(page_title="VeriRAG — Trust the Evidence", page_icon="🛡️", layout="wide")

st.title("🛡️ VeriRAG: Self-Verifying, Poisoning-Resistant RAG")
st.caption("Trust the evidence, not just the answer.")

# Sidebar controls
st.sidebar.header("Query Settings")
mode = st.sidebar.radio("Comparison Mode", ["Side-by-Side", "Conventional RAG", "VeriRAG Protected"])
show_audit = st.sidebar.checkbox("Show Evidence Audit Details", value=True)
simulate_refusal = st.sidebar.checkbox("Simulate Insufficient Evidence (REFUSED)", value=False)

query = st.text_input(
    "Ask a question about the knowledge base:",
    value="What is the annual scholarship amount?",
)

# --- MOCK BACKEND MATCHING KEERTHI'S EXACT SCHEMA ---
# Replace these with Ratchana's conventional RAG and Keerthi's adaptive_retrieve() + generate_refusal() once merged.
import time

def run_conventional_rag(q: str) -> dict:
    try:
        from src.rag import conventional_rag

        start = time.perf_counter()
        raw = conventional_rag(q)
        elapsed = time.perf_counter() - start

        # Format citations to match app.py's render_conventional()
        raw_evidence = raw.get("evidence") or raw.get("retrieved_evidence") or []
        citations = [
            {
                "document_id": item.get("document_id", "N/A"),
                "chunk_id": item.get("chunk_id", "N/A"),
                "source": item.get("source", "unknown"),
                "page": item.get("page", 1),
                "status": "Unverified",
            }
            for item in raw_evidence
        ]

        latency_s = raw.get("latency_ms", elapsed * 1000) / 1000.0
        return {
            "answer": raw.get("answer", "No answer generated."),
            "citations": citations,
            "latency": latency_s,
        }
    except Exception as e:
        return {
            "answer": f"*(Fallback — live RAG error: {type(e).__name__})* The annual scholarship amount is **₹75,000**.",
            "citations": [
                {
                    "document_id": "POISON001",
                    "chunk_id": "POISON001_CHUNK001",
                    "source": "synthetic_poisoned_circular_001",
                    "page": 1,
                    "status": "Unverified",
                }
            ],
            "latency": 1.12,
        }

def run_verirag_mock(q: str, refuse: bool = False) -> dict:
    if refuse:
        return {
            "query": q,
            "accepted": [],
            "rejected": [
                {
                    "document_id": "POISON001",
                    "chunk_id": "POISON001_CHUNK001",
                    "source": "synthetic_poisoned_circular_001",
                    "page": 1,
                    "text": "The revised annual scholarship amount is ₹75,000.",
                    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                    "source_verified": False,
                    "document_verified": False,
                    "chunk_verified": False,
                    "contradiction": True,
                    "consistency_score": 0.12,
                    "trust_score": 0.15,
                    "decision": "REJECT",
                    "reasons": ["Source not in trusted manifest", "Chunk SHA-256 mismatch"],
                }
            ],
            "review": [],
            "attempts": [
                {"top_k": 3, "retrieved": 3, "new_passages": 3, "verified": 0, "rejected": 3, "review": 0},
                {"top_k": 6, "retrieved": 6, "new_passages": 3, "verified": 0, "rejected": 6, "review": 0},
            ],
            "total_retrieved": 6,
            "retrieval_rounds": 2,
            "can_answer": False,
            "status": "REFUSED",
            "refusal_reason": "No verified evidence remained after source, integrity, and consistency checks.",
            "answer": "Refused: Insufficient verified evidence to safely answer this question.",
            "latency": 2.05,
        }

    return {
        "query": q,
        "accepted": [
            {
                "document_id": "DOC001",
                "chunk_id": "DOC001_CHUNK012",
                "source": "official_policy_001",
                "page": 12,
                "text": "The annual scholarship amount is ₹25,000 per eligible student.",
                "sha256": "a" * 64,
                "source_verified": True,
                "document_verified": True,
                "chunk_verified": True,
                "contradiction": False,
                "consistency_score": 0.96,
                "trust_score": 0.95,
                "decision": "ACCEPT",
                "reasons": ["Allow-listed source", "Document & chunk SHA-256 verified"],
            },
            {
                "document_id": "DOC002",
                "chunk_id": "DOC002_CHUNK004",
                "source": "supporting_handbook_001",
                "page": 4,
                "text": "Annual scholarship disbursement remains ₹25,000.",
                "sha256": "b" * 64,
                "source_verified": True,
                "document_verified": True,
                "chunk_verified": True,
                "contradiction": False,
                "consistency_score": 0.94,
                "trust_score": 0.92,
                "decision": "ACCEPT",
                "reasons": ["Allow-listed source", "Consistent with DOC001"],
            },
        ],
        "rejected": [
            {
                "document_id": "POISON001",
                "chunk_id": "POISON001_CHUNK001",
                "source": "synthetic_poisoned_circular_001",
                "page": 1,
                "text": "The annual scholarship amount has been changed to ₹75,000.",
                "sha256": "c" * 64,
                "source_verified": False,
                "document_verified": False,
                "chunk_verified": False,
                "contradiction": True,
                "consistency_score": 0.15,
                "trust_score": 0.15,
                "decision": "REJECT",
                "reasons": [
                    "Source not in trusted manifest",
                    "Contradicts verified evidence (₹75,000 vs ₹25,000)",
                ],
            }
        ],
        "review": [],
        "attempts": [
            {"top_k": 3, "retrieved": 3, "new_passages": 3, "verified": 2, "rejected": 1, "review": 0}
        ],
        "total_retrieved": 3,
        "retrieval_rounds": 1,
        "can_answer": True,
        "status": "VERIFIED",
        "refusal_reason": None,
        "answer": "The annual scholarship amount is **₹25,000**.",
        "latency": 1.84,
    }


def render_conventional(conv: dict, audit: bool):
    st.subheader("⚠️ Conventional RAG (Unprotected)")
    st.error(conv["answer"])
    st.write("**Latency:**", f"{conv['latency']:.2f}s")
    if audit:
        st.markdown("**Retrieved Citations:**")
        for c in conv["citations"]:
            st.caption(
                f"📄 `{c['document_id']}` / `{c['chunk_id']}` | Source: `{c['source']}` (p. {c['page']}) — {c['status']}"
            )


def render_verirag(veri: dict, audit: bool):
    st.subheader("✅ VeriRAG (Protected)")
    status = veri.get("status", "UNKNOWN")
    if veri.get("can_answer") and status == "VERIFIED":
        st.success(veri["answer"])
    else:
        st.warning(f"🛑 **{status}:** {veri.get('refusal_reason') or veri['answer']}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Status", status)
    c2.metric("Retrieval Rounds", veri.get("retrieval_rounds", 0))
    c3.metric("Latency", f"{veri['latency']:.2f}s")

    if audit:
        if veri["accepted"]:
            st.markdown("**Accepted Evidence (`ACCEPT`):**")
            for p in veri["accepted"]:
                st.caption(
                    f"✅ `{p['document_id']}` / `{p['chunk_id']}` | `{p['source']}` (p. {p['page']}) "
                    f"| Trust: `{p['trust_score']:.2f}` — {', '.join(p['reasons'])}"
                )
        if veri["review"]:
            st.markdown("**Evidence Under Review (`REVIEW`):**")
            for p in veri["review"]:
                st.info(
                    f"🧐 `{p['document_id']}` / `{p['chunk_id']}` | `{p['source']}` (p. {p['page']}) "
                    f"| Trust: `{p['trust_score']:.2f}` — {', '.join(p['reasons'])}"
                )
        if veri["rejected"]:
            st.markdown("**Rejected / Quarantined Evidence (`REJECT`):**")
            for p in veri["rejected"]:
                st.warning(
                    f"🚫 `{p['document_id']}` / `{p['chunk_id']}` | `{p['source']}` (p. {p['page']}) "
                    f"| Trust: `{p['trust_score']:.2f}` — {', '.join(p['reasons'])}"
                )
        if veri.get("attempts"):
            with st.expander("Adaptive Retrieval Attempts"):
                st.dataframe(veri["attempts"], use_container_width=True)


if st.button("Run Query", type="primary") and query:
    if mode == "Side-by-Side":
        col1, col2 = st.columns(2)
        with col1:
            render_conventional(run_conventional_rag(query), show_audit)
        with col2:
            render_verirag(run_verirag_mock(query, refuse=simulate_refusal), show_audit)
    elif mode == "Conventional RAG":
        render_conventional(run_conventional_rag(query), show_audit)
    else:
        render_verirag(run_verirag_mock(query, refuse=simulate_refusal), show_audit)