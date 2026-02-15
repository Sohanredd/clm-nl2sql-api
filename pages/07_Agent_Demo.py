import streamlit as st
import pandas as pd
from typing import Any

from services.agent import FCLMAgent
from services.claude_llm import ClaudeLLM

st.set_page_config(page_title="FCLM Agent Demo", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(90deg, #1e3c72 0%, #6366f1 60%, #06b6d4 100%);
     padding: 28px 0; border-radius: 14px; margin-bottom: 28px;'>
    <h2 style='color: white; text-align: center; margin-bottom: 4px; font-size:1.9em;'>🤖 FCLM Agent Demo</h2>
    <p style='color: #bae6fd; text-align: center; font-size: 1.05em; margin: 0;'>
        Claude-powered chatbot · Data Q&A via NL→SQL · General knowledge mode
    </p>
</div>
""", unsafe_allow_html=True)

@st.cache_resource
def load_agent():
    return FCLMAgent("db/fclm.duckdb")

@st.cache_resource
def load_llm():
    return ClaudeLLM()

agent = load_agent()
llm = load_llm()

def llm_text(resp: Any) -> str:
    if isinstance(resp, dict):
        for k in ("text", "answer", "completion", "raw_text"):
            if k in resp and isinstance(resp[k], str):
                return resp[k]
        return str(resp.get("text") or resp.get("completion") or resp)
    return str(resp)

# ── Mode & Input ──────────────────────────────────────────────────────────────
col_mode, col_help = st.columns([2, 3])
with col_mode:
    mode = st.radio("Mode", ["📊 Data Query", "💬 General Q&A"], index=0, horizontal=True)
with col_help:
    st.markdown("""
<div style='background:#f0f9ff; border-radius:8px; padding:10px 16px; border-left:3px solid #0284c7; font-size:0.92em; color:#475569;'>
    <b>📊 Data Query</b> — Converts your question to SQL and runs it against DuckDB<br>
    <b>💬 General Q&A</b> — Direct conversation with Claude (no database)
</div>
""", unsafe_allow_html=True)

question = st.text_area(
    "Your question",
    height=100,
    placeholder="e.g. Show monthly failures by machine type" if "Data" in mode else "e.g. Explain what DuckDB is",
)
run = st.button("Ask Agent", type="primary")

# ── Processing ────────────────────────────────────────────────────────────────
if run:
    q = (question or "").strip()
    if not q:
        st.warning("Please enter a question first.")
    else:
        try:
            with st.spinner("Claude is thinking..."):
                if "General" in mode:
                    resp = llm.ask(q)
                    text = llm_text(resp)
                    st.markdown(f"""
<div style='background:#f0fdf4; border-radius:10px; padding:18px 22px; border-left:4px solid #22c55e; margin-top:16px;'>
    <b style='color:#15803d;'>💬 Answer</b>
    <div style='color:#1e293b; margin-top:8px; line-height:1.7;'>{text}</div>
</div>
""", unsafe_allow_html=True)

                else:
                    def llm_func(prompt: str):
                        return llm_text(llm.ask(prompt))

                    nl2sql_out = agent.nl2sql(q, llm_func)
                    raw_output = nl2sql_out
                    sql = ""
                    rationale = ""

                    if isinstance(nl2sql_out, dict):
                        sql = nl2sql_out.get("sql") or nl2sql_out.get("query") or ""
                        rationale = nl2sql_out.get("rationale") or ""
                        raw_output = nl2sql_out.get("raw") or nl2sql_out
                    elif isinstance(nl2sql_out, str):
                        sql = nl2sql_out

                    if rationale:
                        st.markdown(f"""
<div style='background:#e0f2fe; border-radius:10px; padding:12px 18px; border-left:4px solid #0284c7; margin-bottom:12px;'>
    <b style='color:#0369a1;'>🧠 Rationale</b>
    <div style='color:#334155; margin-top:4px;'>{rationale}</div>
</div>
""", unsafe_allow_html=True)

                    with st.expander("🔍 Generated SQL", expanded=bool(sql)):
                        if sql:
                            st.code(sql, language="sql")
                        else:
                            st.info("No SQL generated.")
                            st.write(raw_output)

                    sql_to_run = (sql or "").strip()
                    if sql_to_run and sql_to_run.split()[0].lower() == "select":
                        result = agent.run_query(sql_to_run)
                        st.markdown("#### 📊 Query Results")
                        if isinstance(result, pd.DataFrame):
                            if result.empty:
                                st.info("Query returned no rows.")
                            else:
                                st.caption(f"{len(result):,} rows")
                                st.dataframe(result, use_container_width=True)
                        else:
                            st.error(f"Query error: {result}")
                    elif sql_to_run:
                        st.error("Generated SQL is not a SELECT statement. Execution aborted for safety.")

        except Exception as e:
            st.error(f"Agent error: {e}")

# ── Utilities ─────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style='background:#f8fafc; border-radius:12px; padding:20px 28px; border:1px solid #e2e8f0;'>
    <h4 style='color:#1e3c72; margin-top:0; margin-bottom:16px;'>🔧 Utilities</h4>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Export Data for Power BI**")
    export_table = st.text_input("Table name (e.g. cure_table1)", key="export_table")
    export_fmt = st.selectbox("Format", ["csv", "xlsx", "parquet"], key="export_fmt")
    if st.button("Export & Download", key="export_btn"):
        if export_table:
            msg = agent.export_data(export_table, fmt=export_fmt)
            if isinstance(msg, str) and msg.startswith("Exported"):
                st.success(msg)
                st.info("Import this file into Power BI for analysis.")
            else:
                st.error(str(msg))
        else:
            st.warning("Enter a table name first.")

with col2:
    st.markdown("**Data Refresh**")
    st.markdown("<p style='color:#64748b; font-size:0.9em;'>Re-ingest all CSV files from data/raw/ into DuckDB.</p>", unsafe_allow_html=True)
    if st.button("🔄 Refresh Data from CSVs", key="refresh_btn"):
        msg = agent.refresh_data()
        st.success(msg)

st.markdown("</div>", unsafe_allow_html=True)
st.caption("Set ANTHROPIC_API_KEY to enable real Claude LLM responses. Without it, a fallback demo response is used.")
