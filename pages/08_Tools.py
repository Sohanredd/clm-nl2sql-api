import streamlit as st

st.set_page_config(page_title="FCLM Tools & Technologies", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(90deg, #1e3c72 0%, #6366f1 60%, #06b6d4 100%);
     padding: 28px 0; border-radius: 14px; margin-bottom: 28px;'>
    <h2 style='color: white; text-align: center; margin-bottom: 4px; font-size:1.9em;'>🛠️ Tools & Technologies</h2>
    <p style='color: #bae6fd; text-align: center; font-size: 1.05em; margin: 0;'>
        The full stack powering FCLM Analytics
    </p>
</div>
""", unsafe_allow_html=True)

# ── Tool Cards ────────────────────────────────────────────────────────────────
TOOL_SECTIONS = [
    {
        "title": "🤖 AI & LLMs",
        "color": "#6366f1",
        "bg": "#f5f3ff",
        "border": "#c4b5fd",
        "tools": [
            ("Anthropic Claude 3.5", "Primary LLM for NL→SQL, rationale generation, and agent Q&A"),
            ("GitHub Copilot", "AI-powered code completion, refactoring, and generation"),
            ("OpenAI GPT-4", "Prompt engineering experiments and validation"),
            ("Hugging Face Transformers", "NLP model experimentation and fine-tuning"),
        ],
    },
    {
        "title": "🗄️ Data & Database",
        "color": "#0284c7",
        "bg": "#f0f9ff",
        "border": "#bae6fd",
        "tools": [
            ("DuckDB", "Embedded in-process OLAP analytics database — fast column scans"),
            ("Pandas", "Data wrangling, profiling, describe(), and export utilities"),
            ("CSV / Parquet", "Raw input datasets and optimized columnar storage format"),
            ("SQLAlchemy", "ORM abstraction for database connectivity"),
        ],
    },
    {
        "title": "🌐 Web & API",
        "color": "#059669",
        "bg": "#f0fdf4",
        "border": "#a7f3d0",
        "tools": [
            ("Streamlit", "Multi-page Python web app framework — zero-JS UI"),
            ("FastAPI", "High-performance REST API for NL→SQL and Power BI integration"),
            ("Uvicorn / Hypercorn", "ASGI servers for serving the FastAPI backend"),
            ("Plotly Express", "Interactive charts: bar, pie, line, scatter, histogram"),
        ],
    },
    {
        "title": "🔒 Security & Quality",
        "color": "#d97706",
        "bg": "#fffbeb",
        "border": "#fde68a",
        "tools": [
            ("SQL Guardrails", "SELECT-only enforcement, table whitelist, LIMIT injection"),
            ("Audit Logging", "Every SQL query logged to _audit_log with timestamp"),
            ("Tenacity", "Exponential back-off retry logic for API calls"),
            ("pytest", "Unit tests for NL→SQL guardrails and edge cases"),
        ],
    },
    {
        "title": "💻 Dev Platform",
        "color": "#7c3aed",
        "bg": "#fdf4ff",
        "border": "#e9d5ff",
        "tools": [
            ("Python 3.10+", "Core language for all logic, data processing, and API"),
            ("VS Code", "Primary IDE with Copilot and Python extension"),
            ("GitHub", "Version control, branching, pull requests, CI"),
            ("Jupyter Notebooks", "Exploratory data analysis and prototype scripting"),
        ],
    },
    {
        "title": "🧰 Utilities",
        "color": "#0f766e",
        "bg": "#f0fdfa",
        "border": "#a7f3d0",
        "tools": [
            ("python-dotenv", "Secure API key and environment variable management"),
            ("DiskCache", "TTL-based caching for schema introspection and query results"),
            ("openpyxl / xlsxwriter", "Excel export support for data download"),
            ("Requests", "HTTP calls for external API integration"),
        ],
    },
]

for section in TOOL_SECTIONS:
    st.markdown(f"""
<div style='background:{section["bg"]}; border-radius:12px; padding:20px 24px; margin-bottom:20px; border:1px solid {section["border"]};'>
    <h3 style='color:{section["color"]}; margin-top:0; margin-bottom:14px;'>{section["title"]}</h3>
    <div style='display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:12px;'>
""", unsafe_allow_html=True)
    for tool_name, tool_desc in section["tools"]:
        st.markdown(f"""
<div style='background:white; border-radius:8px; padding:12px 16px; border-left:3px solid {section["color"]};'>
    <b style='color:{section["color"]}; font-size:1em;'>{tool_name}</b>
    <p style='color:#64748b; font-size:0.88em; margin:4px 0 0 0;'>{tool_desc}</p>
</div>
""", unsafe_allow_html=True)
    st.markdown("</div></div>", unsafe_allow_html=True)
