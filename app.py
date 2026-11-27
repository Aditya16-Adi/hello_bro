import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="InsightLab | CSV Analytics", page_icon="📊", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top:1.4rem}
    [data-testid="stMetric"] {background:linear-gradient(135deg,#15243b,#20213c);padding:16px;border:1px solid #334765;border-radius:14px}
    .hero {padding:1.4rem;border-radius:18px;background:linear-gradient(110deg,#132c4b,#24223f);border:1px solid #334765;margin-bottom:1rem}
    .hero h1 {margin:0;color:#f5f7ff}
    .hero p {color:#c0cbe0;margin:.4rem 0 0}
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    '<div class="hero"><h1>📊 InsightLab</h1><p>Upload a CSV. Explore your data. Discover patterns, outliers, relationships and trends.</p></div>',
    unsafe_allow_html=True,
)


with st.sidebar:
    st.header("Workspace")
    upload = st.file_uploader("Upload a CSV dataset", type=["csv"])
    st.caption("Analysis is performed locally in this app.")



if upload is None:
    st.info("Upload a CSV file using the sidebar to begin.")
    a, b, c, d = st.columns(4)
    a.markdown("**📌 Overview**\nDataset size, columns, types, sample records")
    b.markdown("**🧹 Data quality**\nMissing values and duplicates")
    c.markdown("**📈 Visual EDA**\nInteractive distributions and charts")
    d.markdown("**🔎 Insights**\nCorrelations, outliers and clues")
    st.stop()


# Read the uploaded CSV, trying a fallback encoding if needed.
try:
    df = pd.read_csv(upload)
except UnicodeDecodeError:
    # Rewind the uploaded file before retrying with an alternate encoding.
    upload.seek(0)
    try:
        df = pd.read_csv(upload, encoding="latin-1")
    except Exception as e:
        st.error(f"CSV reading error: {e}")
        st.stop()
except Exception as e:
    st.error(f"CSV reading error: {e}")
    st.stop()

if df.empty:
    st.warning("The uploaded CSV contains no data rows.")
    st.stop()

# Identify column types and basic data-quality statistics.
numeric = df.select_dtypes(include=np.number).columns.tolist()
date_cols = []
for col in df.columns:
    if col not in numeric:
        parsed = pd.to_datetime(df[col], errors="coerce")
        if len(df) and parsed.notna().mean() >= 0.75:
            date_cols.append(col)

categorical = [c for c in df.columns if c not in numeric and c not in date_cols]
missing_total = int(df.isna().sum().sum())
duplicates = int(df.duplicated().sum())
memory_mb = df.memory_usage(deep=True).sum() / 1024**2

st.subheader("Dataset overview")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Rows", f"{len(df):,}")
m2.metric("Columns", f"{df.shape[1]:,}")
m3.metric("Missing cells", f"{missing_total:,}", f"{missing_total / df.size * 100:.1f}% of cells" if df.size else "")
m4.metric("Duplicate rows", f"{duplicates:,}")
m5.metric("Memory", f"{memory_mb:.2f} MB")

tabs = st.tabs(["🧭 Overview", "🧹 Data quality", "📊 Distributions", "🔗 Relationships", "⏳ Trends", "🧠 Insights", "⬇️ Export"])

profile = pd.DataFrame(
    {
        "Column": df.columns,
        "Data type": [str(df[c].dtype) for c in df.columns],
        "Unique values": [df[c].nunique(dropna=True) for c in df.columns],
        "Missing": [int(df[c].isna().sum()) for c in df.columns],
        "Missing %": [round(df[c].isna().mean() * 100, 2) for c in df.columns],
    }
)