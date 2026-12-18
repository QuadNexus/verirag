import streamlit as st
import pandas as pd

from src.rag import conventional_rag
from src.embeddings import retrieve as embeddings_retrieve
from src.protected_rag import protected_rag
from src.pdf_registry import load_pdf_registry

st.set_page_config(
    page_title="VeriRAG",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ VeriRAG")
st.caption(
    "Self-Verifying, Poisoning-Resistant RAG"
)

documents, chunks = load_pdf_registry()

a, b = st.columns(2)
a.metric("Approved Documents", len(documents))
b.metric("Approved Chunks", len(chunks))

if not documents:
    st.warning(
        "Source approval pending. Protected RAG "
        "will refuse unverified evidence."
    )

st.sidebar.header("Query Settings")

mode = st.sidebar.radio(
    "Comparison Mode",
    [
        "Side-by-Side",
        "Conventional RAG",
        "VeriRAG Protected"
    ]
)

audit = st.sidebar.checkbox(
    "Show Evidence Audit", value=True
)

query = st.text_input(
    "Ask a scholarship question",
    "What are the scholarship eligibility criteria?"
)


def render(result, protected=False):
    status = result["status"]

    if status == "refused":
        st.warning(result["answer"])
    else:
        st.markdown(result["answer"])

    a, b = st.columns(2)

    a.metric("Status", status.upper())
    b.metric(
        "Latency",
        f"{result['latency_ms']:.0f} ms"
    )

    if protected:
        a, b, c = st.columns(3)

        a.metric(
            "Accepted",
            len(result["accepted_evidence"])
        )

        b.metric(
            "Rejected",
            len(result["quarantined_evidence"])
        )

        c.metric(
            "Under Review",
            len(result["review_evidence"])
        )

        st.write(
            "Retrieval rounds:",
            result["retrieval_attempts"]
        )

    if audit:
        groups = [
            ("Retrieved Evidence", "retrieved_evidence"),
            ("Accepted Evidence", "accepted_evidence"),
            ("Quarantined Evidence", "quarantined_evidence"),
            ("Under Review", "review_evidence")
        ]

        for label, key in groups:
            passages = result.get(key, [])

            if passages:
                with st.expander(
                    f"{label} ({len(passages)})"
                ):
                    st.dataframe(
                        pd.DataFrame(passages),
                        use_container_width=True
                    )

        if result.get("attempts"):
            with st.expander("Adaptive Retrieval Trace"):
                st.dataframe(
                    pd.DataFrame(result["attempts"])
                )


def run_pipeline(protected):
    try:
        with st.spinner("Processing evidence..."):
            if protected:
                result = protected_rag(
                    query,
                    k=3,
                    retrieve_fn=embeddings_retrieve
                )
            else:
                result = conventional_rag(
                    query,
                    k=5,
                    retrieve_fn=embeddings_retrieve
                )

        render(result, protected)

    except Exception as error:
        st.error(
            f"Pipeline error: {type(error).__name__}"
        )
        st.caption(
            "Check local dependencies and API configuration."
        )

if st.button("Analyze Question", type="primary"):
    if not query.strip():
        st.warning("Enter a question.")
    elif mode == "Side-by-Side":
        left, right = st.columns(2)

        with left:
            st.subheader("Conventional RAG")
            run_pipeline(False)

        with right:
            st.subheader("VeriRAG Protected")
            run_pipeline(True)

    elif mode == "Conventional RAG":
        run_pipeline(False)

    else:
        run_pipeline(True)

st.divider()
st.caption(
    "Live pipeline results. No simulated answers or metrics."
)
