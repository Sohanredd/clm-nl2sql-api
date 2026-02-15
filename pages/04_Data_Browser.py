import streamlit as st
import pandas as pd
import plotly.express as px
from lib.data_io import connect_db, list_tables, get_table, get_schema

st.set_page_config(page_title="FCLM Data Browser", layout="wide")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='background: linear-gradient(90deg, #1e3c72 0%, #6366f1 60%, #06b6d4 100%);
     padding: 28px 0; border-radius: 14px; margin-bottom: 28px;'>
    <h2 style='color: white; text-align: center; margin-bottom: 4px; font-size:1.9em;'>🗂️ Data Browser</h2>
    <p style='color: #bae6fd; text-align: center; font-size: 1.05em; margin: 0;'>
        Browse tables · Inspect schemas · View statistics · Download data
    </p>
</div>
""", unsafe_allow_html=True)

conn = connect_db()
tables = list_tables(conn)
selected_table = st.selectbox("Select table", tables)

if selected_table:
    df = get_table(conn, selected_table)
    schema = get_schema(conn, selected_table)

    # Summary badges
    num_rows = len(df)
    num_cols = len(df.columns)
    num_nulls = int(df.isnull().sum().sum())
    col_a, col_b, col_c, col_d = st.columns(4)
    for c, icon, val, lbl in [
        (col_a, "📋", f"{num_rows:,}", "Rows"),
        (col_b, "🔢", f"{num_cols}", "Columns"),
        (col_c, "⚠️", f"{num_nulls}", "Null values"),
        (col_d, "💾", f"{df.memory_usage(deep=True).sum() // 1024} KB", "Memory"),
    ]:
        c.markdown(f"""
<div style='background:#f0f9ff; border-radius:10px; padding:14px; text-align:center; border:1px solid #bae6fd;'>
    <div style='font-size:1.3em;'>{icon}</div>
    <div style='font-size:1.4em; font-weight:700; color:#0369a1;'>{val}</div>
    <div style='font-size:0.82em; color:#64748b;'>{lbl}</div>
</div>
""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    tab_preview, tab_schema, tab_stats, tab_viz = st.tabs(
        ["📋 Preview", "🏗️ Schema", "📊 Statistics", "📈 Quick Viz"]
    )

    with tab_preview:
        search = st.text_input("Search rows (filter any column)", "", placeholder="Type to filter…")
        display_df = df.copy()
        if search:
            mask = display_df.apply(lambda col: col.astype(str).str.contains(search, case=False, na=False))
            display_df = display_df[mask.any(axis=1)]
            st.caption(f"Showing {len(display_df):,} of {num_rows:,} rows matching '{search}'")
        else:
            st.caption(f"Showing first 100 of {num_rows:,} rows")
            display_df = display_df.head(100)
        st.dataframe(display_df, use_container_width=True)
        st.download_button(
            "⬇️ Download full table as CSV",
            df.to_csv(index=False),
            f"{selected_table}.csv",
            mime="text/csv",
        )

    with tab_schema:
        schema_rows = []
        for col_name, col_type in zip(schema["columns"], schema["types"]):
            null_count = int(df[col_name].isnull().sum())
            unique_count = df[col_name].nunique()
            sample = str(df[col_name].dropna().iloc[0]) if not df[col_name].dropna().empty else "—"
            schema_rows.append({
                "Column": col_name,
                "Type": col_type,
                "Nulls": null_count,
                "Unique Values": unique_count,
                "Sample": sample[:60],
            })
        st.dataframe(pd.DataFrame(schema_rows), use_container_width=True, hide_index=True)

    with tab_stats:
        st.dataframe(
            df.describe(include="all").transpose().reset_index().rename(columns={"index": "Column"}),
            use_container_width=True,
            hide_index=True,
        )

    with tab_viz:
        num_c = [c for c in df.columns if df[c].dtype in ["float64", "int64"]]
        cat_c = [c for c in df.columns if df[c].dtype == "object"]
        v1, v2 = st.columns(2)
        with v1:
            if cat_c:
                pick = st.selectbox("Categorical column (bar chart)", cat_c, key="viz_cat")
                counts = df[pick].value_counts().head(15).reset_index()
                counts.columns = [pick, "count"]
                fig = px.bar(counts, x=pick, y="count", color="count",
                             color_continuous_scale="Blues", title=f"Top values in {pick}")
                fig.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
        with v2:
            if num_c:
                pick_n = st.selectbox("Numeric column (histogram)", num_c, key="viz_num")
                fig2 = px.histogram(df, x=pick_n, nbins=25, color_discrete_sequence=["#6366f1"],
                                    title=f"Distribution of {pick_n}")
                fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig2, use_container_width=True)
