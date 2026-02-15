import streamlit as st

st.set_page_config(page_title="FCLM Home", layout="wide")

# ── Hero Banner ───────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(135deg, #1e3c72 0%, #6366f1 50%, #06b6d4 100%);
     padding: 48px 0 36px 0; border-radius: 16px; margin-bottom: 32px; text-align:center;'>
    <div style='font-size:3em; margin-bottom:8px;'>🏭</div>
    <h1 style='color: white; margin-bottom: 8px; font-size:2.2em; font-weight:700; letter-spacing:-0.5px;'>
        FCLM Analytics Platform
    </h1>
    <p style='color: #bae6fd; font-size: 1.2em; margin-top: 0;'>
        AI-powered natural language analytics for modern manufacturing
    </p>
    <div style='margin-top:20px; display:flex; justify-content:center; gap:20px; flex-wrap:wrap;'>
        <span style='background:rgba(255,255,255,0.15); color:white; border-radius:20px; padding:6px 18px; font-size:0.9em;'>🤖 Claude LLM</span>
        <span style='background:rgba(255,255,255,0.15); color:white; border-radius:20px; padding:6px 18px; font-size:0.9em;'>🦆 DuckDB</span>
        <span style='background:rgba(255,255,255,0.15); color:white; border-radius:20px; padding:6px 18px; font-size:0.9em;'>⚡ FastAPI</span>
        <span style='background:rgba(255,255,255,0.15); color:white; border-radius:20px; padding:6px 18px; font-size:0.9em;'>📊 Streamlit</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Impact Stats Row ──────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
for col, icon, val, label in [
    (c1, "⚡", "Seconds", "Analytics turnaround"),
    (c2, "📉", "95%", "Manual errors reduced"),
    (c3, "🔒", "100%", "SELECT-only guardrails"),
    (c4, "📊", "3 Tables", "Manufacturing datasets"),
]:
    col.markdown(f"""
<div style='background:#f0f9ff; border-radius:12px; padding:20px; text-align:center; border:1px solid #bae6fd;'>
    <div style='font-size:1.8em;'>{icon}</div>
    <div style='font-size:1.6em; font-weight:700; color:#0369a1; margin:6px 0;'>{val}</div>
    <div style='font-size:0.9em; color:#64748b;'>{label}</div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Problem / Solution ────────────────────────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("""
<div style='background:#fef2f2; border-radius:12px; padding:24px; border-left:4px solid #ef4444; margin-bottom:16px;'>
    <h3 style='color:#dc2626; margin-top:0; margin-bottom:12px;'>❌ The Problem</h3>
    <ul style='color:#374151; font-size:1.02em; line-height:1.8; margin:0; padding-left:18px;'>
        <li>Manual analytics are slow, error-prone, and siloed</li>
        <li>Business users can't self-serve insights from manufacturing data</li>
        <li>Integrating new data sources (SAP, MES, IoT) is complex and costly</li>
        <li>SQL expertise required to query operational databases</li>
    </ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div style='background:#f0fdf4; border-radius:12px; padding:24px; border-left:4px solid #22c55e;'>
    <h3 style='color:#16a34a; margin-top:0; margin-bottom:12px;'>✅ Our Solution</h3>
    <ul style='color:#374151; font-size:1.02em; line-height:1.8; margin:0; padding-left:18px;'>
        <li>Unified DuckDB backend for fast, scalable analytics queries</li>
        <li>Natural language Q&amp;A powered by Anthropic Claude</li>
        <li>Role-based access, enterprise security &amp; audit logging</li>
        <li>Automated data quality checks and versioning</li>
        <li>Interactive dashboards for real-time monitoring</li>
        <li>Modular architecture for easy integration &amp; expansion</li>
    </ul>
</div>
""", unsafe_allow_html=True)

with col_right:
    st.markdown("""
<div style='background:#eff6ff; border-radius:12px; padding:24px; border-left:4px solid #3b82f6; margin-bottom:16px;'>
    <h3 style='color:#1d4ed8; margin-top:0; margin-bottom:12px;'>🤖 AI Features</h3>
    <ul style='color:#374151; font-size:1.02em; line-height:1.8; margin:0; padding-left:18px;'>
        <li><b>NL→SQL:</b> Ask questions in plain English, get instant SQL + charts</li>
        <li><b>Agent Chatbot:</b> Multi-mode Claude agent (data + general Q&amp;A)</li>
        <li><b>Schema-aware prompts:</b> Table-specific SQL generation</li>
        <li><b>Guardrails:</b> SELECT-only enforcement, whitelisted tables</li>
    </ul>
</div>
""", unsafe_allow_html=True)

    st.markdown("""
<div style='background:#fdf4ff; border-radius:12px; padding:24px; border-left:4px solid #a855f7;'>
    <h3 style='color:#7e22ce; margin-top:0; margin-bottom:12px;'>🚀 Future Roadmap</h3>
    <ul style='color:#374151; font-size:1.02em; line-height:1.8; margin:0; padding-left:18px;'>
        <li>SAP, MES, and IoT real-time data connectors</li>
        <li>Predictive analytics &amp; anomaly detection</li>
        <li>Automated root cause analysis</li>
        <li>Cloud data lake integration (Azure, AWS, GCP)</li>
        <li>Digital twin modeling &amp; ML deployment</li>
    </ul>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Quick Start Guide ─────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(135deg, #f8fafc, #e0f2fe); border-radius:14px; padding:28px 36px; border:1px solid #bae6fd;'>
    <h3 style='color:#0369a1; margin-top:0; text-align:center; margin-bottom:20px;'>🗺️ Quick Start Guide</h3>
    <div style='display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:16px;'>
        <div style='background:white; border-radius:10px; padding:16px; border-top:3px solid #6366f1;'>
            <div style='font-size:1.4em; margin-bottom:6px;'>1️⃣</div>
            <b style='color:#1e3c72;'>Home</b>
            <p style='color:#64748b; font-size:0.9em; margin:4px 0 0 0;'>Review platform overview &amp; architecture</p>
        </div>
        <div style='background:white; border-radius:10px; padding:16px; border-top:3px solid #06b6d4;'>
            <div style='font-size:1.4em; margin-bottom:6px;'>2️⃣</div>
            <b style='color:#1e3c72;'>Dashboard</b>
            <p style='color:#64748b; font-size:0.9em; margin:4px 0 0 0;'>Explore KPIs and interactive charts</p>
        </div>
        <div style='background:white; border-radius:10px; padding:16px; border-top:3px solid #8b5cf6;'>
            <div style='font-size:1.4em; margin-bottom:6px;'>3️⃣</div>
            <b style='color:#1e3c72;'>NL→SQL</b>
            <p style='color:#64748b; font-size:0.9em; margin:4px 0 0 0;'>Ask natural language questions about your data</p>
        </div>
        <div style='background:white; border-radius:10px; padding:16px; border-top:3px solid #10b981;'>
            <div style='font-size:1.4em; margin-bottom:6px;'>4️⃣</div>
            <b style='color:#1e3c72;'>Data Browser</b>
            <p style='color:#64748b; font-size:0.9em; margin:4px 0 0 0;'>Browse tables, schemas, and statistics</p>
        </div>
        <div style='background:white; border-radius:10px; padding:16px; border-top:3px solid #f59e0b;'>
            <div style='font-size:1.4em; margin-bottom:6px;'>5️⃣</div>
            <b style='color:#1e3c72;'>Database</b>
            <p style='color:#64748b; font-size:0.9em; margin:4px 0 0 0;'>Run SQL, manage snapshots &amp; exports</p>
        </div>
        <div style='background:white; border-radius:10px; padding:16px; border-top:3px solid #ef4444;'>
            <div style='font-size:1.4em; margin-bottom:6px;'>6️⃣</div>
            <b style='color:#1e3c72;'>Agent Demo</b>
            <p style='color:#64748b; font-size:0.9em; margin:4px 0 0 0;'>Chat with the Claude-powered data agent</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.info("All data is synthetic manufacturing data for demo purposes. No confidential information is shown.")
