import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

from ask_data.src.nl_to_sql import nl_to_sql
from services.claude_llm import ClaudeLLM

st.set_page_config(page_title="FCLM NL→SQL", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(90deg, #1e3c72 0%, #6366f1 60%, #06b6d4 100%);
     padding: 28px 0; border-radius: 14px; margin-bottom: 28px;'>
    <h2 style='color: white; text-align: center; margin-bottom: 4px; font-size:1.9em;'>🤖 Natural Language → SQL</h2>
    <p style='color: #bae6fd; text-align: center; font-size: 1.05em; margin: 0;'>
        Ask questions in plain English · Claude generates SQL · Instant results & charts
    </p>
</div>
""", unsafe_allow_html=True)

db_path = "db/fclm.duckdb"
conn = duckdb.connect(db_path, read_only=True)

# ── Claude API Status Banner ───────────────────────────────────────────────────
@st.cache_data(ttl=60)
def _check_claude_status() -> bool:
    """Returns True if Claude API is responding, False otherwise."""
    try:
        llm = ClaudeLLM()
        if not llm.client or not llm.api_key:
            return False
        resp = llm.ask("Reply with the single word: ok")
        bad = ["credit balance", "LLM error", "Error code: 4", "API not available"]
        return not any(b in resp for b in bad)
    except Exception:
        return False

_claude_available = _check_claude_status()
if _claude_available:
    st.markdown("""
<div style='background:#f0fdf4; border-radius:8px; padding:10px 18px; margin-bottom:12px;
     border-left:4px solid #22c55e; display:flex; align-items:center; gap:10px;'>
    <span style='font-size:1.2em;'>🟢</span>
    <span style='color:#15803d; font-weight:600;'>Claude AI is active</span>
    <span style='color:#166534; font-size:0.9em;'>&nbsp;— queries are powered by Claude.</span>
</div>
""", unsafe_allow_html=True)
else:
    st.markdown("""
<div style='background:#fffbeb; border-radius:8px; padding:10px 18px; margin-bottom:12px;
     border-left:4px solid #f59e0b; display:flex; align-items:center; gap:10px;'>
    <span style='font-size:1.2em;'>🟡</span>
    <span style='color:#b45309; font-weight:600;'>Rule-based mode</span>
    <span style='color:#78350f; font-size:0.9em;'>&nbsp;— Claude API unavailable. Queries use smart keyword matching. Results are accurate but less nuanced than AI-generated SQL.</span>
</div>
""", unsafe_allow_html=True)

# ── Schema Introspection ──────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def get_schema_cached():
    _conn = duckdb.connect(db_path, read_only=True)
    tables = _conn.execute("SHOW TABLES").fetchdf()["name"].tolist()
    schema = {}
    for t in tables:
        cols = _conn.execute(f"PRAGMA table_info('{t}')").fetchdf()
        schema[t] = [{"column_name": row[1], "column_type": row[2]} for row in cols.values]
    _conn.close()
    return schema

schema = get_schema_cached()

# ── Auto Chart ────────────────────────────────────────────────────────────────
def auto_chart(df):
    """Pick and render the best chart for a result dataframe."""
    if df.empty:
        st.info("Query returned no rows.")
        return
    num_cols = df.select_dtypes(include="number").columns.tolist()
    str_cols = df.select_dtypes(include="object").columns.tolist()
    date_cols = [c for c in df.columns if any(k in c.lower() for k in ["date", "time", "month", "year"])]

    if date_cols and num_cols:
        try:
            df2 = df.copy()
            df2[date_cols[0]] = pd.to_datetime(df2[date_cols[0]], errors="coerce")
            fig = px.line(df2, x=date_cols[0], y=num_cols[0], markers=True,
                          color_discrete_sequence=["#6366f1"])
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
            return
        except Exception:
            pass

    if str_cols and num_cols:
        fig = px.bar(df, x=str_cols[0], y=num_cols[0],
                     color=num_cols[0], color_continuous_scale="Blues",
                     title=f"{num_cols[0]} by {str_cols[0]}")
        fig.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
        return

    if num_cols and len(df) > 1:
        fig = px.histogram(df, x=num_cols[0], nbins=20,
                           color_discrete_sequence=["#06b6d4"])
        fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
        return

    st.dataframe(df, use_container_width=True)

# ── Example Questions ─────────────────────────────────────────────────────────
EXAMPLES = [
    "Show total failures by machine type",
    "What is the average O2 usage per month?",
    "List the top 10 records from gas_mixing_system",
    "Count records by date in cure_table1",
    "Show monthly failure counts grouped by machine",
]

st.markdown("#### 💡 Example Questions — click to try")
ex_cols = st.columns(len(EXAMPLES))
clicked = None
for i, ex in enumerate(EXAMPLES):
    if ex_cols[i].button(ex, key=f"ex_{i}", use_container_width=True):
        clicked = ex

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
if clicked:
    st.session_state["qa_question"] = clicked
question = st.text_input(
    "Ask a question about FCLM manufacturing data",
    value=st.session_state.get("qa_question", ""),
    placeholder="e.g. Show monthly failures by machine, Total O2 usage by month ...",
    key="qa_input",
)
if question:
    st.session_state["qa_question"] = question

run = st.button("Generate Answer", type="primary")

# ── Processing ────────────────────────────────────────────────────────────────
if (run or clicked) and question:
    with st.spinner("Claude is generating SQL..."):
        result = nl_to_sql(question, schema)

    sql = result.get("sql", "")
    rationale = result.get("rationale", "")
    used_fallback = result.get("used_fallback", False)

    badge = (
        "<span style='background:#fef3c7; color:#92400e; border-radius:10px; "
        "padding:2px 10px; font-size:0.78em; font-weight:600; margin-left:8px;'>Rule-based</span>"
        if used_fallback else
        "<span style='background:#dcfce7; color:#166534; border-radius:10px; "
        "padding:2px 10px; font-size:0.78em; font-weight:600; margin-left:8px;'>Claude AI</span>"
    )

    st.markdown(f"""
<div style='background:#e0f2fe; border-radius:10px; padding:14px 20px; margin-bottom:16px; border-left:4px solid #0284c7;'>
    <span style='font-size:1.1em;'>🧠</span>
    <span style='color:#0369a1; font-weight:600; margin-left:6px;'>Rationale</span>{badge}
    <div style='color:#334155; font-size:1.02em; margin-top:6px;'>{rationale or "SQL generated."}</div>
</div>
""", unsafe_allow_html=True)

    with st.expander("🔍 View Generated SQL", expanded=True):
        st.code(sql, language="sql")

    st.markdown("#### 📊 Query Results")
    try:
        df = conn.execute(sql).fetchdf()
        if df.empty:
            st.info("Query ran successfully but returned no rows.")
        else:
            st.caption(f"{len(df):,} rows returned")
            tab_chart, tab_table = st.tabs(["📈 Chart", "📋 Table"])
            with tab_chart:
                auto_chart(df)
            with tab_table:
                st.dataframe(df, use_container_width=True)
                st.download_button(
                    "⬇️ Download CSV",
                    df.to_csv(index=False),
                    "query_result.csv",
                    mime="text/csv",
                )
    except Exception as e:
        st.error(f"SQL execution failed: {e}")
        st.info("Try rephrasing your question or check the generated SQL above.")
