import streamlit as st
import plotly.express as px
from lib.data_io import connect_db, list_tables, get_table, get_schema
from lib.viz import bar_chart, pie_chart, timeseries_chart

st.set_page_config(page_title="FCLM Dashboard", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(90deg, #1e3c72 0%, #6366f1 60%, #06b6d4 100%);
     padding: 28px 0; border-radius: 14px; margin-bottom: 28px;'>
    <h2 style='color: white; text-align: center; margin-bottom: 4px; font-size:1.9em;'>📊 FCLM Analytics Dashboard</h2>
    <p style='color: #bae6fd; text-align: center; font-size: 1.05em; margin: 0;'>
        Live manufacturing KPIs · Interactive chart explorer · Business insights
    </p>
</div>
""", unsafe_allow_html=True)

conn = connect_db()
tables = list_tables(conn)

# ── KPI Row ───────────────────────────────────────────────────────────────────
st.markdown("#### 📈 Key Metrics")
kpi_cols = st.columns(len(tables))
colors = ["#6366f1", "#06b6d4", "#10b981", "#f59e0b"]
for i, table in enumerate(tables):
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    kpi_cols[i].markdown(f"""
<div style='background: linear-gradient(135deg, {colors[i % len(colors)]}18, {colors[i % len(colors)]}08);
     border-radius: 12px; padding: 20px; text-align: center;
     border: 1px solid {colors[i % len(colors)]}44;'>
    <div style='font-size: 2em; font-weight: 700; color: {colors[i % len(colors)]};'>{count:,}</div>
    <div style='color: #475569; font-size: 0.85em; margin-top: 4px;'>{table}</div>
    <div style='color: #94a3b8; font-size: 0.78em;'>total records</div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Table & Chart Explorer ────────────────────────────────────────────────────
st.markdown("#### 🔍 Table & Chart Explorer")

col_sel, col_chart = st.columns([1, 3])
with col_sel:
    selected_table = st.selectbox("Table", tables)
    schema = get_schema(conn, selected_table)
    df = get_table(conn, selected_table)
    chart_type = st.radio("Chart type", ["Bar", "Pie / Donut", "Time-Series", "Histogram"])
    col = st.selectbox("Column", schema["columns"])

with col_chart:
    if chart_type == "Bar":
        bar_chart(df, col)
    elif chart_type == "Pie / Donut":
        pie_chart(df, col)
    elif chart_type == "Time-Series":
        dt_col = next(
            (c for c in schema["columns"] if any(k in c.lower() for k in ["date", "time", "month", "year"])),
            None,
        )
        if dt_col:
            timeseries_chart(df, dt_col)
        else:
            st.warning("No datetime column detected for time-series. Try Bar or Histogram instead.")
    elif chart_type == "Histogram":
        num_cols = [c for c in schema["columns"] if df[c].dtype in ["float64", "int64"]]
        if num_cols:
            h_col = st.selectbox("Numeric column", num_cols, key="hist_col")
            fig = px.histogram(
                df, x=h_col, nbins=30,
                title=f"Distribution of {h_col}",
                color_discrete_sequence=["#6366f1"],
            )
            fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No numeric columns found for histogram.")

# ── Table Preview ─────────────────────────────────────────────────────────────
with st.expander(f"📋 Table Preview — {selected_table} (first 50 rows)", expanded=False):
    st.dataframe(df.head(50), use_container_width=True)

# ── Filters ───────────────────────────────────────────────────────────────────
with st.expander("🔎 Column Filters", expanded=False):
    st.markdown("<p style='color:#6366f1; font-size:1em; margin-bottom:8px;'>Filter the table by categorical column values</p>", unsafe_allow_html=True)
    cat_cols = [c for c in schema["columns"] if df[c].dtype == "object"]
    filter_values = {}
    if cat_cols:
        filter_cols = st.columns(min(4, len(cat_cols)))
        for idx, c in enumerate(cat_cols):
            vals = df[c].dropna().unique().tolist()
            filter_values[c] = filter_cols[idx % 4].selectbox(f"{c}", ["All"] + sorted(vals), key=f"filter_{c}")
    filtered_df = df.copy()
    for c, val in filter_values.items():
        if val != "All":
            filtered_df = filtered_df[filtered_df[c] == val]
    if st.button("Reset Filters", key="reset_filters"):
        for c in filter_values:
            if f"filter_{c}" in st.session_state:
                del st.session_state[f"filter_{c}"]
        st.rerun()
    st.caption(f"Showing {len(filtered_df):,} of {len(df):,} rows after filters")
    st.dataframe(filtered_df, use_container_width=True)

# ── Business Impact ───────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style='display:grid; grid-template-columns:repeat(4,1fr); gap:16px;'>
    <div style='background:#f0fdf4; border-radius:10px; padding:16px; text-align:center; border:1px solid #bbf7d0;'>
        <div style='font-size:1.5em;'>⏱️</div>
        <div style='color:#15803d; font-weight:700; margin:4px 0;'>Days → Seconds</div>
        <div style='color:#64748b; font-size:0.85em;'>Analytics turnaround</div>
    </div>
    <div style='background:#eff6ff; border-radius:10px; padding:16px; text-align:center; border:1px solid #bfdbfe;'>
        <div style='font-size:1.5em;'>📉</div>
        <div style='color:#1d4ed8; font-weight:700; margin:4px 0;'>95% Reduction</div>
        <div style='color:#64748b; font-size:0.85em;'>Manual errors</div>
    </div>
    <div style='background:#fdf4ff; border-radius:10px; padding:16px; text-align:center; border:1px solid #e9d5ff;'>
        <div style='font-size:1.5em;'>📈</div>
        <div style='color:#7e22ce; font-weight:700; margin:4px 0;'>All Levels</div>
        <div style='color:#64748b; font-size:0.85em;'>Data-driven decisions</div>
    </div>
    <div style='background:#fff7ed; border-radius:10px; padding:16px; text-align:center; border:1px solid #fed7aa;'>
        <div style='font-size:1.5em;'>🔒</div>
        <div style='color:#c2410c; font-weight:700; margin:4px 0;'>Enterprise</div>
        <div style='color:#64748b; font-size:0.85em;'>Role-based security</div>
    </div>
</div>
""", unsafe_allow_html=True)
