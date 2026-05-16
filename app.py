import streamlit as st
import pandas as pd
from data_processor import load_data, get_summary_stats, get_column_info
from llm_chain import get_ai_insight, interpret_query
from chart_generator import generate_chart

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DataLens AI",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Inter:wght@400;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #0d0d0d; color: #e0e0e0; }

    .main-title {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.6rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00f5a0, #00d9f5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .subtitle { color: #888; font-size: 1rem; margin-top: 0.2rem; }

    .metric-card {
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .metric-val { font-size: 1.6rem; font-weight: 700; color: #00f5a0; }
    .metric-label { font-size: 0.75rem; color: #666; text-transform: uppercase; letter-spacing: 0.08em; }

    .insight-box {
        background: #111;
        border-left: 3px solid #00f5a0;
        border-radius: 0 8px 8px 0;
        padding: 1rem 1.2rem;
        margin-top: 0.8rem;
        font-size: 0.95rem;
        line-height: 1.7;
        color: #ccc;
    }
    .section-header {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: #00f5a0;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        margin-bottom: 0.4rem;
    }
    div[data-testid="stSidebar"] { background-color: #111; border-right: 1px solid #1e1e1e; }
    .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        border: 1px solid #2e2e2e !important;
        color: #e0e0e0 !important;
        border-radius: 8px !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #00f5a0, #00d9f5) !important;
        color: #000 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔭 DataLens AI")
    st.markdown("<span style='color:#666;font-size:0.85rem'>Natural Language Data Explorer</span>", unsafe_allow_html=True)
    st.divider()

    uploaded_file = st.file_uploader("Upload CSV Dataset", type=["csv"])
    st.caption("Max 200 MB · CSV format")

    st.divider()
    st.markdown("<span class='section-header'>Chart Type</span>", unsafe_allow_html=True)
    chart_type = st.selectbox(
        "Preferred Chart",
        ["Auto (AI decides)", "Bar", "Line", "Scatter", "Histogram", "Box", "Heatmap"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("<span class='section-header'>Sample Queries</span>", unsafe_allow_html=True)
    samples = [
        "Show sales trend over time",
        "Which category has the highest average?",
        "Distribution of the numeric columns",
        "Correlation between two variables",
        "Top 10 values by revenue",
    ]
    for s in samples:
        if st.button(s, key=s, use_container_width=True):
            st.session_state["query_input"] = s

# ── Main area ──────────────────────────────────────────────────────────────────
st.markdown('<p class="main-title">🔭 DataLens AI</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Upload a dataset · Ask anything · Get instant charts & AI insights</p>', unsafe_allow_html=True)
st.divider()

if uploaded_file is None:
    st.markdown("""
    <div style='text-align:center;padding:4rem 0;color:#444;'>
        <div style='font-size:4rem'>📂</div>
        <div style='font-size:1.1rem;margin-top:1rem;'>Upload a CSV file from the sidebar to get started</div>
        <div style='font-size:0.85rem;margin-top:0.5rem;color:#333;'>Supports any structured CSV — sales, logs, survey data, financial records…</div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Load data ──────────────────────────────────────────────────────────────────
df = load_data(uploaded_file)
col_info = get_column_info(df)
stats = get_summary_stats(df)

# ── Dataset overview cards ─────────────────────────────────────────────────────
st.markdown('<p class="section-header">Dataset Overview</p>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
metrics = [
    (c1, str(df.shape[0]), "Rows"),
    (c2, str(df.shape[1]), "Columns"),
    (c3, str(col_info["numeric_cols"]), "Numeric"),
    (c4, str(col_info["categorical_cols"]), "Categorical"),
]
for col, val, label in metrics:
    with col:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{val}</div><div class="metric-label">{label}</div></div>', unsafe_allow_html=True)

st.divider()

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🧠 Ask AI", "📊 Charts", "📋 Data Preview"])

# ── Tab 1: Ask AI ──────────────────────────────────────────────────────────────
with tab1:
    st.markdown('<p class="section-header">Ask your data anything</p>', unsafe_allow_html=True)

    default_query = st.session_state.get("query_input", "")
    user_query = st.text_input(
        "Query",
        value=default_query,
        placeholder="e.g. Which month had the highest sales?",
        label_visibility="collapsed",
    )

    if st.button("🔍 Analyze", use_container_width=False):
        if user_query.strip():
            with st.spinner("Thinking with LLaMA 3…"):
                chart_spec = interpret_query(user_query, col_info, chart_type)
                insight = get_ai_insight(user_query, df, col_info, stats)

            st.markdown('<p class="section-header">AI Insight</p>', unsafe_allow_html=True)
            st.markdown(f'<div class="insight-box">{insight}</div>', unsafe_allow_html=True)

            if chart_spec:
                st.markdown('<p class="section-header" style="margin-top:1.5rem">Generated Chart</p>', unsafe_allow_html=True)
                fig = generate_chart(df, chart_spec)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Please enter a query.")

# ── Tab 2: Charts ──────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<p class="section-header">Explore Data Visually</p>', unsafe_allow_html=True)
    numeric_cols = [c for c, t in col_info["columns"].items() if t == "numeric"]
    categorical_cols = [c for c, t in col_info["columns"].items() if t == "categorical"]

    if not numeric_cols:
        st.info("No numeric columns detected for charting.")
    else:
        col_a, col_b = st.columns(2)
        with col_a:
            x_col = st.selectbox("X-axis", df.columns.tolist())
        with col_b:
            y_col = st.selectbox("Y-axis", numeric_cols)

        manual_chart = st.selectbox("Chart Type", ["Bar", "Line", "Scatter", "Histogram", "Box"])
        if st.button("Generate Chart", use_container_width=True):
            spec = {"chart_type": manual_chart.lower(), "x": x_col, "y": y_col}
            fig = generate_chart(df, spec)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

# ── Tab 3: Data preview ────────────────────────────────────────────────────────
with tab3:
    st.markdown('<p class="section-header">Raw Data</p>', unsafe_allow_html=True)
    st.dataframe(df.head(100), use_container_width=True)
    with st.expander("Statistical Summary"):
        st.dataframe(df.describe(), use_container_width=True)
    st.caption(f"Showing first 100 of {len(df)} rows.")
