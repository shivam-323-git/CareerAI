"""
IntelliRAG — Streamlit Monitoring Dashboard

Real-time visualization of RAG pipeline metrics:
- Evaluation scores over time (faithfulness, relevance, precision, recall)
- Query latency distribution
- Document ingestion stats
- Live query testing interface
"""

import streamlit as st
import json
from pathlib import Path
import requests

# --- Page Config ---
st.set_page_config(
    page_title="IntelliRAG Dashboard",
    page_icon="📊",
    layout="wide",
)

# --- Styling ---
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.8;
    }
    .pass { color: #4ade80; }
    .fail { color: #f87171; }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.title("📊 IntelliRAG — Monitoring Dashboard")
st.markdown("Real-time metrics for the production RAG pipeline")
st.divider()

# --- API Configuration ---
API_BASE = st.sidebar.text_input("API URL", value="http://localhost:8000")
EVAL_DIR = st.sidebar.text_input("Eval Results Dir", value="eval_results")

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["📈 Evaluation Metrics", "🔍 Live Query", "📁 Ingestion"])


# ═══════════════════════════════════════
# TAB 1: Evaluation Metrics
# ═══════════════════════════════════════
with tab1:
    eval_path = Path(EVAL_DIR)

    if eval_path.exists():
        eval_files = sorted(eval_path.glob("eval_*.json"), reverse=True)

        if eval_files:
            # Load latest result
            with open(eval_files[0], "r") as f:
                latest = json.load(f)

            # Metric cards
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                score = latest.get("faithfulness", 0)
                status = "pass" if score > 0.95 else "fail"
                st.metric("Faithfulness", f"{score:.2%}", delta="Target: >95%")

            with col2:
                score = latest.get("answer_relevancy", 0)
                st.metric("Answer Relevancy", f"{score:.2%}", delta="Target: >80%")

            with col3:
                score = latest.get("context_precision", 0)
                st.metric("Context Precision", f"{score:.2%}", delta="Target: >80%")

            with col4:
                score = latest.get("context_recall", 0)
                status = "pass" if score > 0.85 else "fail"
                st.metric("Context Recall", f"{score:.2%}", delta="Target: >85%")

            with col5:
                latency = latest.get("avg_latency_ms", 0)
                status = "pass" if latency < 1500 else "fail"
                st.metric("Avg Latency", f"{latency:.0f}ms", delta="Target: <1500ms")

            st.divider()

            # Historical trend
            if len(eval_files) > 1:
                st.subheader("📈 Score Trends Over Time")
                history = []
                for ef in eval_files[:20]:
                    with open(ef, "r") as f:
                        history.append(json.load(f))

                import pandas as pd
                df = pd.DataFrame(history)
                if "timestamp" in df.columns:
                    df["timestamp"] = pd.to_datetime(df["timestamp"])
                    df = df.set_index("timestamp").sort_index()
                    metric_cols = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]
                    available = [c for c in metric_cols if c in df.columns]
                    if available:
                        st.line_chart(df[available])

            # Raw results table
            st.subheader("📋 Recent Evaluation Runs")
            results_data = []
            for ef in eval_files[:10]:
                with open(ef, "r") as f:
                    d = json.load(f)
                    results_data.append(d)
            if results_data:
                st.dataframe(results_data, use_container_width=True)

        else:
            st.info("No evaluation results found. Run an evaluation first.")
    else:
        st.warning(f"Eval directory '{EVAL_DIR}' not found. Run an evaluation to generate results.")


# ═══════════════════════════════════════
# TAB 2: Live Query Testing
# ═══════════════════════════════════════
with tab2:
    st.subheader("🔍 Ask IntelliRAG")

    question = st.text_input("Enter your question:", placeholder="What is retrieval-augmented generation?")

    col_a, col_b = st.columns(2)
    use_reranking = col_a.checkbox("Use Re-ranking", value=True)
    use_guardrails = col_b.checkbox("Use Guardrails", value=True)

    if st.button("Ask", type="primary") and question:
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_BASE}/query",
                    json={
                        "question": question,
                        "use_reranking": use_reranking,
                        "use_guardrails": use_guardrails,
                    },
                    timeout=30,
                )
                if response.status_code == 200:
                    data = response.json()

                    # Answer
                    st.markdown("### Answer")
                    st.markdown(data["answer"])

                    # Guardrail status
                    if data["is_grounded"]:
                        st.success(f"✅ Grounded (confidence: {data['confidence_score']:.0%})")
                    else:
                        st.error(f"⚠️ Potential hallucination detected (confidence: {data['confidence_score']:.0%})")
                        if data["flagged_claims"]:
                            st.warning("Flagged claims: " + ", ".join(data["flagged_claims"]))

                    # Sources
                    st.markdown("### Sources")
                    for src in data["sources"]:
                        st.markdown(f"- **{src['source']}** (chunk {src['chunk_index']}, rerank score: {src.get('rerank_score', 'N/A')})")
                else:
                    st.error(f"API error: {response.status_code} — {response.text}")
            except requests.ConnectionError:
                st.error(f"Cannot connect to API at {API_BASE}. Is the server running?")


# ═══════════════════════════════════════
# TAB 3: Document Ingestion
# ═══════════════════════════════════════
with tab3:
    st.subheader("📁 Upload Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF or Markdown file",
        type=["pdf", "md"],
    )

    if uploaded_file and st.button("Ingest Document", type="primary"):
        with st.spinner(f"Ingesting {uploaded_file.name}..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                response = requests.post(f"{API_BASE}/ingest", files=files, timeout=60)

                if response.status_code == 200:
                    data = response.json()
                    st.success(f"✅ {data['message']}")
                    st.metric("Chunks Created", data["chunks_created"])
                else:
                    st.error(f"Ingestion failed: {response.text}")
            except requests.ConnectionError:
                st.error(f"Cannot connect to API at {API_BASE}.")


# --- Footer ---
st.divider()
st.caption("IntelliRAG v1.0 — Production-Grade RAG with Evaluation Pipeline")
