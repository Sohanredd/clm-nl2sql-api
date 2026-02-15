import streamlit as st
import pandas as pd
import plotly.express as px


def bar_chart(df, col):
    counts = df[col].value_counts().head(15).reset_index()
    counts.columns = [col, "count"]
    fig = px.bar(
        counts, x=col, y="count",
        title=f"Top values — {col}",
        color="count",
        color_continuous_scale="Blues",
    )
    fig.update_layout(showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)


def pie_chart(df, col):
    counts = df[col].value_counts().head(10).reset_index()
    counts.columns = [col, "count"]
    fig = px.pie(
        counts, names=col, values="count",
        title=f"Distribution — {col}",
        hole=0.4,
        color_discrete_sequence=px.colors.sequential.Blues_r,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True)


def timeseries_chart(df, dt_col):
    df = df.copy()
    df[dt_col] = pd.to_datetime(df[dt_col], errors="coerce")
    ts = df.groupby(df[dt_col].dt.date).size().reset_index()
    ts.columns = ["date", "count"]
    fig = px.line(
        ts, x="date", y="count",
        title=f"Records over time — {dt_col}",
        markers=True,
        color_discrete_sequence=["#6366f1"],
    )
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
