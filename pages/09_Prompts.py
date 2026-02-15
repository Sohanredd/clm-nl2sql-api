import streamlit as st

st.set_page_config(page_title="FCLM Dev Prompts", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(90deg, #1e3c72 0%, #6366f1 60%, #06b6d4 100%);
     padding: 28px 0; border-radius: 14px; margin-bottom: 28px;'>
    <h2 style='color: white; text-align: center; margin-bottom: 4px; font-size:1.9em;'>📝 Dev Prompts & Build Notes</h2>
    <p style='color: #bae6fd; text-align: center; font-size: 1.05em; margin: 0;'>
        Key prompts given to GitHub Copilot &amp; Claude to build this platform
    </p>
</div>
""", unsafe_allow_html=True)

prompts = [
    {
        "title": "Workspace and File Structure",
        "category": "Setup",
        "color": "#6366f1",
        "prompt": "Create a project workspace with the following structure: data/raw (for CSVs), db (for DuckDB database), outputs (for charts and previews), scripts (for Python scripts), and pages (for Streamlit app pages).",
    },
    {
        "title": "Ingest CSV Files as Tables",
        "category": "Data Pipeline",
        "color": "#0284c7",
        "prompt": "Write a Python script to ingest CSV files from data/raw into DuckDB. Each CSV (cure_table1.csv, gas_mixing_system.csv, O2_Gas_Data_FCLM.csv) should become a table with matching names. Handle schema inference and data types automatically.",
    },
    {
        "title": "Dataset to Database Workflow",
        "category": "Data Pipeline",
        "color": "#0284c7",
        "prompt": "Automate loading datasets into DuckDB, ensuring each table is accessible for analytics. Validate row counts and schema for each table after ingestion.",
    },
    {
        "title": "Claude API Integration",
        "category": "AI / LLM",
        "color": "#7c3aed",
        "prompt": "Integrate Anthropic Claude API to translate natural language questions into SQL. Use Claude's capabilities to parse user intent, generate safe SELECT SQL, and provide step-by-step rationale for each query.",
    },
    {
        "title": "Natural Language to SQL (NL→SQL)",
        "category": "AI / LLM",
        "color": "#7c3aed",
        "prompt": "Develop a module to convert natural language questions to DuckDB SQL using schema-aware prompts. Return JSON with keys: sql, rationale. Extract JSON from the Claude response robustly with fallback SQL extraction.",
    },
    {
        "title": "FastAPI Backend",
        "category": "API",
        "color": "#059669",
        "prompt": "Create a FastAPI backend with endpoints: /nl2sql, /query, /powerbi/query, /export, /refresh. Secure with X-API-Key header authentication. Return structured JSON for Power BI integration.",
    },
    {
        "title": "Multi-Page Streamlit App",
        "category": "Frontend",
        "color": "#d97706",
        "prompt": "Build a multi-page Streamlit app: Home, Dashboard, NL→SQL, Data Browser, Database, Agent Demo, Tools, Prompts. Use st.set_page_config with layout='wide'. Add consistent gradient header banners and Plotly charts.",
    },
    {
        "title": "SQL Guardrails & Security",
        "category": "Security",
        "color": "#dc2626",
        "prompt": "Implement SQL guardrails: only allow SELECT statements, whitelist allowed table names using regex, enforce LIMIT 1000, log all queries to an _audit_log table with timestamp. Abort execution if non-SELECT SQL is generated.",
    },
    {
        "title": "UI/UX Professional Styling",
        "category": "Frontend",
        "color": "#d97706",
        "prompt": "Upgrade all pages: replace st.bar_chart/st.line_chart with Plotly Express, add gradient hero banners, styled KPI cards with colored borders, st.tabs() for multi-section pages, and search/filter in Data Browser.",
    },
]

# Category filter
all_cats = sorted(set(p["category"] for p in prompts))
selected_cats = st.multiselect("Filter by category", all_cats, default=all_cats)
filtered = [p for p in prompts if p["category"] in selected_cats]

st.markdown(f"<p style='color:#64748b;'>Showing {len(filtered)} of {len(prompts)} prompts</p>", unsafe_allow_html=True)

for i, p in enumerate(filtered):
    st.markdown(f"""
<div style='background:#fff; border-radius:12px; padding:20px 26px; margin-bottom:16px;
     box-shadow:0 2px 12px rgba(0,0,0,0.07); border-left:4px solid {p["color"]};'>
    <div style='display:flex; align-items:center; gap:12px; margin-bottom:10px;'>
        <span style='font-size:1.1em; font-weight:700; color:{p["color"]};'>{p["title"]}</span>
        <span style='background:{p["color"]}18; color:{p["color"]}; border-radius:12px;
               padding:2px 10px; font-size:0.78em; font-weight:600;'>{p["category"]}</span>
    </div>
    <div style='color:#475569; font-size:0.97em; line-height:1.65;'>{p["prompt"]}</div>
</div>
""", unsafe_allow_html=True)

