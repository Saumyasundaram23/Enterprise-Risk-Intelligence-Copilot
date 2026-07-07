import streamlit as st
import requests
import json
from datetime import datetime

st.set_page_config(
    page_title="Risk Intelligence Copilot",
    page_icon="🛡️",
    layout="wide",
)

API_BASE = "http://localhost:8000/v1"

st.title("Enterprise Risk Intelligence Copilot")
st.caption("Ask questions about risk policies, generate SQL queries, compare reports, and get executive summaries grounded in cited sources.")

tab_query, tab_sql, tab_compare, tab_eval = st.tabs([
    "RAG Query", "SQL Generation", "Report Compare", "Evaluation"
])

with tab_query:
    st.subheader("Ask a Question")
    col1, col2 = st.columns([3, 1])

    with col1:
        question = st.text_input(
            "Your question",
            placeholder="e.g., What are the top technology risks for Q2 2026?",
            key="query_input",
        )

    with col2:
        top_k = st.slider("Sources", 1, 25, 5, key="query_topk")

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        quarter_filter = st.selectbox("Quarter", ["", "2026-Q1", "2026-Q2"], key="qf")
    with col_f2:
        bu_filter = st.selectbox("Business Unit", ["", "Technology", "Third-Party Technology", "Finance Tech"], key="buf")
    with col_f3:
        doc_filter = st.selectbox("Document Type", ["", "policy", "risk_report"], key="df")

    if st.button("Submit Query", type="primary"):
        with st.spinner("Retrieving and generating answer..."):
            filters = {}
            if quarter_filter:
                filters["quarter"] = quarter_filter
            if bu_filter:
                filters["business_unit"] = bu_filter
            if doc_filter:
                filters["doc_type"] = doc_filter

            try:
                resp = requests.post(
                    f"{API_BASE}/query",
                    json={
                        "question": question,
                        "filters": filters if filters else None,
                        "top_k": top_k,
                    },
                )
                data = resp.json()

                if data.get("refused"):
                    st.warning(f"Answer refused: {data.get('reason', 'Insufficient evidence')}")
                else:
                    st.success(f"Confidence: {data.get('confidence', 0):.0%}")

                    st.markdown("### Answer")
                    st.markdown(data.get("answer", "No answer generated"))

                    if data.get("risk_categories"):
                        st.markdown("### Risk Categories")
                        st.write(", ".join(data["risk_categories"]))

                    if data.get("recommended_action"):
                        st.info(f"**Recommended Action:** {data['recommended_action']}")

                    st.markdown("### Sources")
                    for src in data.get("sources", []):
                        st.caption(
                            f"**{src.get('document', 'Unknown')}**, "
                            f"Section: {src.get('section', 'N/A')}, "
                            f"Page: {src.get('page', 'N/A')}, "
                            f"Score: {src.get('score', 0):.2f}"
                        )

                    st.caption(
                        f"Latency: {data.get('latency_ms', 0):.0f}ms | "
                        f"Cost: ${data.get('cost_usd', 0):.4f}"
                    )
            except Exception as e:
                st.error(f"Error: {e}")

with tab_sql:
    st.subheader("Natural Language → Safe SQL")
    st.caption("Ask a data question and get a validated SELECT-only SQL query.")

    sql_question = st.text_input(
        "Data question",
        placeholder="e.g., Show high-risk vendors with overdue controls",
        key="sql_input",
    )

    if st.button("Generate SQL", type="primary"):
        with st.spinner("Generating safe SQL..."):
            try:
                resp = requests.post(
                    f"{API_BASE}/sql",
                    json={"question": sql_question},
                )
                data = resp.json()
                st.code(data.get("generated_sql", "-- No SQL generated"), language="sql")
                st.info(f"Validated: {data.get('validated')} | Rows: {data.get('row_count', 0)}")
                st.markdown(data.get("summary", ""))
                if data.get("table_preview"):
                    st.table(data["table_preview"])
            except Exception as e:
                st.error(f"Error: {e}")

with tab_compare:
    st.subheader("Compare Two Reports")
    col_a, col_b = st.columns(2)
    with col_a:
        doc_a = st.text_input("Document A", "etra_q1_2026.md", key="doca")
    with col_b:
        doc_b = st.text_input("Document B", "etra_q2_2026.md", key="docb")

    if st.button("Compare Reports", type="primary"):
        with st.spinner("Comparing..."):
            try:
                resp = requests.post(
                    f"{API_BASE}/compare",
                    json={"document_a": doc_a, "document_b": doc_b},
                )
                data = resp.json()
                result = data.get("result", data)

                st.markdown("### Executive Summary")
                st.write(result.get("executive_summary", "No summary available"))

                col1, col2 = st.columns(2)
                with col1:
                    if result.get("new_risks"):
                        st.warning(f"New Risks: {', '.join(result['new_risks'])}" if result['new_risks'] else "No new risks")
                    if result.get("closed_risks"):
                        st.success(f"Closed Risks: {', '.join(result['closed_risks'])}")
                with col2:
                    if result.get("worsening_business_units"):
                        st.error(f"Worsening BUs: {', '.join(result['worsening_business_units'])}")

                if result.get("rating_changes"):
                    st.table(result["rating_changes"])
            except Exception as e:
                st.error(f"Error: {e}")

with tab_eval:
    st.subheader("Evaluation Dashboard")

    if st.button("Run Evaluation Suite"):
        with st.spinner("Running evaluation on test questions..."):
            try:
                resp = requests.get(f"{API_BASE}/health")
                if resp.status_code != 200:
                    st.error("API not reachable. Start the server first.")
                else:
                    st.info("Evaluation framework available via CLI: `python -m app.evaluation.rag_eval`")
                    st.markdown("**Test questions include:**")
                    st.markdown("""
                    - Policy lookup (e.g., "What does the Vendor Risk Policy say about SLA breaches?")
                    - Data summaries (e.g., "Summarize top technology risks from Q2")
                    - SQL generation (e.g., "Show high-risk vendors with overdue controls")
                    - Report comparison (e.g., "Compare ETRA Q1 vs Q2 2026")
                    - Out-of-scope detection (should trigger refusal)
                    """)
            except Exception as e:
                st.error(f"API not running. Start with: `uvicorn app.main:app --reload`")

st.sidebar.markdown("---")
st.sidebar.caption(f"Enterprise Risk Intelligence Copilot v1.0.0 — {datetime.now().strftime('%Y-%m-%d')}")
