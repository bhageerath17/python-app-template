"""Streamlit application entry point."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="My App", page_icon="📊", layout="wide")

# ── Sidebar ──────────────────────────────────────────────────────────────
st.sidebar.header("Settings")
n_points = st.sidebar.slider("Data points", 50, 2000, 500)
chart_type = st.sidebar.selectbox("Chart type", ["Line", "Bar", "Scatter", "Candlestick"])
show_stats = st.sidebar.toggle("Show statistics", value=True)

# ── Data ─────────────────────────────────────────────────────────────────
# Try loading real data first, fall back to generated sample
data_dir = Path("data")
if (data_dir / "sample_data.csv").exists():
    df = pd.read_csv(data_dir / "sample_data.csv", parse_dates=["timestamp"])
    st.sidebar.success("Loaded data/sample_data.csv")
else:
    dates = pd.date_range("2024-01-01", periods=n_points, freq="h")
    df = pd.DataFrame({
        "timestamp": dates,
        "value": np.cumsum(np.random.randn(n_points)) + 100,
        "volume": np.random.randint(100, 10000, n_points),
        "category": np.random.choice(["A", "B", "C"], n_points),
    })
    st.sidebar.info("Using generated sample data. Run `make cli ARGS=pipeline` to create real data.")

# ── Tabs ─────────────────────────────────────────────────────────────────
tab_chart, tab_analysis, tab_data, tab_about = st.tabs(["Charts", "Analysis", "Data", "About"])

# ── Charts Tab ───────────────────────────────────────────────────────────
with tab_chart:
    st.header("Charts")

    if chart_type == "Line":
        fig = px.line(df, x="timestamp", y="value", color="category" if "category" in df else None,
                      title="Time Series")
    elif chart_type == "Bar":
        fig = px.bar(df.tail(50), x="timestamp", y="volume", color="category" if "category" in df else None,
                     title="Volume (last 50)")
    elif chart_type == "Scatter":
        fig = px.scatter(df, x="value", y="volume", color="category" if "category" in df else None,
                         title="Value vs Volume", opacity=0.6)
    else:
        # Candlestick-style from value column
        daily = df.set_index("timestamp").resample("D")["value"].agg(["first", "max", "min", "last"]).dropna()
        fig = go.Figure(data=go.Candlestick(
            x=daily.index, open=daily["first"], high=daily["max"],
            low=daily["min"], close=daily["last"]
        ))
        fig.update_layout(title="Daily Candlestick", xaxis_rangeslider_visible=False)

    fig.update_layout(template="plotly_dark", height=500)
    st.plotly_chart(fig, use_container_width=True)

# ── Analysis Tab ─────────────────────────────────────────────────────────
with tab_analysis:
    st.header("Analysis")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Mean", f"{df['value'].mean():.2f}")
    col2.metric("Std Dev", f"{df['value'].std():.2f}")
    col3.metric("Min", f"{df['value'].min():.2f}")
    col4.metric("Max", f"{df['value'].max():.2f}")

    if show_stats:
        st.subheader("Distribution")
        fig_hist = px.histogram(df, x="value", nbins=50, color="category" if "category" in df else None,
                                marginal="box", title="Value Distribution")
        fig_hist.update_layout(template="plotly_dark", height=400)
        st.plotly_chart(fig_hist, use_container_width=True)

        if "category" in df.columns:
            st.subheader("By Category")
            cat_stats = df.groupby("category")["value"].describe()
            st.dataframe(cat_stats, use_container_width=True)

    # Load JSON results if available
    results_path = data_dir / "results.json"
    if results_path.exists():
        st.subheader("Pipeline Results")
        results = json.loads(results_path.read_text())
        if "summary" in results:
            st.json(results["summary"])

# ── Data Tab ─────────────────────────────────────────────────────────────
with tab_data:
    st.header("Data Explorer")
    st.dataframe(df, use_container_width=True, height=400)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button("Download CSV", df.to_csv(index=False), "data.csv", "text/csv")
    with col_dl2:
        st.download_button("Download JSON", df.to_json(orient="records", indent=2), "data.json", "application/json")

# ── About Tab ────────────────────────────────────────────────────────────
with tab_about:
    st.header("About")
    st.markdown("""
    ### Python App Template

    **Stack:**
    - **Streamlit** — interactive dashboards (this page)
    - **Plotly** — charts (works in Streamlit + static HTML)
    - **Click + Rich** — CLI tooling (`make cli ARGS="--help"`)
    - **pandas / numpy / polars** — data processing
    - **httpx** — async-ready HTTP client with retry
    - **Pydantic** — data validation
    - **SQLAlchemy** — database ORM
    - **ruff + mypy + pytest** — code quality

    **Quick start:**
    ```bash
    make setup          # Install deps
    make streamlit      # This dashboard
    make serve          # Static HTML dashboard
    make cli ARGS="pipeline"   # Run data pipeline
    ```
    """)
