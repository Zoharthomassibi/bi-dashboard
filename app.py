import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time

# ==========================================
# PAGE CONFIG & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="BI Command Center",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    /* Glassmorphic metric cards */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 16px;
        padding: 18px 20px;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 40px rgba(102, 126, 234, 0.35);
    }
    div[data-testid="stMetricLabel"] {
        color: #a5b4fc !important;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 1.9rem !important;
        font-weight: 800;
    }
    div[data-testid="stMetricDelta"] {
        font-weight: 700;
    }
    /* Headings */
    h1, h2, h3 {
        color: #f8fafc !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(15, 12, 41, 0.85);
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    /* Expander / JSON panel */
    div[data-testid="stExpander"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
    }
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        padding: 0.6rem 1.2rem;
        transition: all 0.25s ease;
    }
    .stButton > button:hover {
        transform: scale(1.03);
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.5);
    }
    /* Hero banner */
    .hero {
        background: linear-gradient(120deg, rgba(102,126,234,0.25), rgba(118,75,162,0.25));
        border: 1px solid rgba(255,255,255,0.15);
        border-radius: 20px;
        padding: 28px 36px;
        margin-bottom: 24px;
        backdrop-filter: blur(10px);
    }
    .hero h1 {
        margin: 0;
        font-size: 2.2rem;
        background: linear-gradient(90deg, #a5b4fc, #f0abfc, #67e8f9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero p {
        color: #cbd5e1;
        margin-top: 6px;
        font-size: 1rem;
    }
    .badge {
        display: inline-block;
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.3);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-right: 8px;
    }
    .badge-warn {
        background: rgba(251, 191, 36, 0.15);
        color: #fbbf24;
        border-color: rgba(251, 191, 36, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# DATA LOADING & CLEANING PIPELINE
# ==========================================
@st.cache_data
def load_and_clean(path="data/sales.csv"):
    df = pd.read_csv(path)
    raw_rows = len(df)

    # Cleaning
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "revenue"])
    df["units"] = pd.to_numeric(df["units"], errors="coerce").fillna(0)
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    df = df.drop_duplicates()

    cleaned_rows = len(df)
    report = {
        "raw_rows": raw_rows,
        "cleaned_rows": cleaned_rows,
        "removed_rows": raw_rows - cleaned_rows,
        "removed_pct": round((raw_rows - cleaned_rows) / raw_rows * 100, 2) if raw_rows else 0,
    }
    return df, report


def detect_anomalies(df, z_thresh=1.8):
    """Flag revenue outliers using Z-score."""
    if df["revenue"].std() == 0 or len(df) < 3:
        return df.assign(is_anomaly=False)
    z = (df["revenue"] - df["revenue"].mean()) / df["revenue"].std()
    return df.assign(is_anomaly=z.abs() > z_thresh)


df, report = load_and_clean()

# ==========================================
# SIDEBAR CONTROLS
# ==========================================
st.sidebar.markdown("## 🎛️ Command Center")
st.sidebar.markdown("---")

live_mode = st.sidebar.toggle("⚡ Live Simulation Mode", value=False)
st.sidebar.caption("Simulates real-time streaming every 2 seconds.")

min_date, max_date = df["date"].min(), df["date"].max()
date_range = st.sidebar.date_input("📅 Date Range", [min_date, max_date])

all_regions = sorted(df["region"].unique())
regions = st.sidebar.multiselect("🌍 Region", all_regions, default=all_regions)

# Cascade filter: categories based on selected regions
cat_pool = sorted(df[df["region"].isin(regions)]["category"].unique()) if regions else []
categories = st.sidebar.multiselect("🗂️ Category", cat_pool, default=cat_pool)

# Cascade filter: products based on selected categories
prod_pool = sorted(df[df["category"].isin(categories)]["product"].unique()) if categories else []
products = st.sidebar.multiselect("📦 Product", prod_pool, default=prod_pool)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🧠 Data Quality")
st.sidebar.metric("Rows Processed", f"{report['cleaned_rows']}/{report['raw_rows']}")
st.sidebar.metric("Duplicates / Invalid Removed", f"{report['removed_rows']} ({report['removed_pct']}%)")

# ==========================================
# FILTERED DATA
# ==========================================
mask = (
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1])) &
    (df["region"].isin(regions)) &
    (df["category"].isin(categories)) &
    (df["product"].isin(products))
)
filtered = df[mask]

if live_mode and not filtered.empty:
    # Append a simulated real-time row
    last_row = filtered.iloc[-1].copy()
    new_date = last_row["date"] + timedelta(days=1)
    new_rev = int(last_row["revenue"] * np.random.uniform(0.85, 1.25))
    new_units = max(1, int(new_rev / (last_row["revenue"] / max(1, last_row["units"]))))
    simulated = pd.DataFrame([{**last_row.to_dict(), "date": new_date, "revenue": new_rev, "units": new_units}])
    filtered = pd.concat([filtered, simulated], ignore_index=True)

# ==========================================
# HERO BANNER
# ==========================================
status_badge = '<span class="badge">● LIVE STREAM</span>' if live_mode else '<span class="badge">● SNAPSHOT</span>'
st.markdown(f"""
<div class="hero">
    <h1>⚡ Business Intelligence Command Center</h1>
    <p>Automated data cleaning · Interactive drill-downs · Anomaly detection · Real-time simulation</p>
    <div style="margin-top:10px;">
        {status_badge}
        <span class="badge badge-warn">Rows: {len(filtered)}</span>
        <span class="badge badge-warn">Range: {date_range[0]} → {date_range[1]}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# KPI CARDS WITH DELTAS
# ==========================================
total_rev = filtered["revenue"].sum()
total_units = filtered["units"].sum()
total_orders = len(filtered)
aov = total_rev / total_orders if total_orders else 0

# Simple month-over-month delta (first half vs second half of filtered range)
mid_idx = len(filtered) // 2
if mid_idx > 0:
    first_half_rev = filtered.iloc[:mid_idx]["revenue"].sum()
    second_half_rev = filtered.iloc[mid_idx:]["revenue"].sum()
    rev_delta = ((second_half_rev - first_half_rev) / first_half_rev * 100) if first_half_rev else 0
else:
    rev_delta = 0

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("💰 Total Revenue", f"Rs. {total_rev:,.0f}", f"{rev_delta:+.1f}%")
col2.metric("🧾 Orders", f"{total_orders:,}", f"{total_orders}")
col3.metric("📦 Units Sold", f"{total_units:,.0f}")
col4.metric("🧮 Avg Order Value", f"Rs. {aov:,.0f}")
col5.metric("🌍 Active Regions", f"{filtered['region'].nunique()}")

st.markdown("---")

# ==========================================
# TABBED ANALYTICS
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends & Forecast", "🔍 Anomaly Radar", "🌐 Deep Breakdown", "📊 Data Quality"])

# ---- TAB 1: Trends & Forecast ----
with tab1:
    st.subheader("Revenue Over Time + Linear Forecast")
    daily = filtered.groupby("date", as_index=False)["revenue"].sum().sort_values("date")

    if len(daily) >= 2:
        # Linear trend forecast (next 7 days)
        x = np.arange(len(daily))
        slope, intercept = np.polyfit(x, daily["revenue"].values, 1)
        future_x = np.arange(len(daily), len(daily) + 7)
        future_dates = pd.date_range(daily["date"].max() + timedelta(days=1), periods=7)
        future_rev = slope * future_x + intercept

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["revenue"], mode="lines+markers",
                                 name="Actual Revenue", line=dict(color="#a5b4fc", width=3)))
        fig.add_trace(go.Scatter(x=future_dates, y=future_rev, mode="lines+markers",
                                 name="Forecast (7d)", line=dict(color="#f0abfc", dash="dash", width=3)))
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified",
            height=420,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add at least 2 data points to see the forecast.")

# ---- TAB 2: Anomaly Radar ----
with tab2:
    st.subheader("🚨 Anomaly Detection (Z-Score Outliers)")
    scored = detect_anomalies(filtered)
    anomalies = scored[scored["is_anomaly"]]

    if not anomalies.empty:
        st.error(f"⚠️ Detected {len(anomalies)} anomalous revenue entries (Z-score > 1.8).")
        fig_anom = px.scatter(
            scored, x="date", y="revenue", color="is_anomaly",
            size="units", hover_data=["region", "category", "product"],
            color_discrete_map={True: "#f43f5e", False: "#6366f1"},
            title="Revenue Scatter with Anomalies Highlighted"
        )
        fig_anom.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=420)
        st.plotly_chart(fig_anom, use_container_width=True)

        with st.expander("View Anomaly Details"):
            st.dataframe(anomalies[["date", "region", "category", "product", "units", "revenue"]])
    else:
        st.success("✅ No anomalies detected in the current filtered window.")

# ---- TAB 3: Deep Breakdown ----
with tab3:
    st.subheader("Hierarchical Revenue Breakdown")
    c1, c2 = st.columns(2)

    with c1:
        cat = filtered.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        fig_bar = px.bar(cat, x="category", y="revenue", color="category",
                         title="Revenue by Category", text_auto=".2s")
        fig_bar.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=380)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        reg = filtered.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        fig_bar2 = px.bar(reg, x="region", y="revenue", color="region",
                          title="Revenue by Region", text_auto=".2s")
        fig_bar2.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=380)
        st.plotly_chart(fig_bar2, use_container_width=True)

    st.subheader("Sunburst: Region → Category → Product")
    if not filtered.empty:
        fig_sun = px.sunburst(
            filtered,
            path=["region", "category", "product"],
            values="revenue",
            color="revenue",
            color_continuous_scale="Viridis",
        )
        fig_sun.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=480)
        st.plotly_chart(fig_sun, use_container_width=True)

    st.subheader("Radar: Regional Performance Comparison")
    radar_df = filtered.groupby("region").agg(
        revenue=("revenue", "sum"),
        units=("units", "sum"),
        orders=("date", "count")
    ).reset_index()

    if len(radar_df) >= 2:
        metrics = ["revenue", "units", "orders"]
        fig_radar = go.Figure()
        for _, row in radar_df.iterrows():
            # Normalize each metric to 0-100 scale
            vals = [
                row["revenue"] / radar_df["revenue"].max() * 100,
                row["units"] / radar_df["units"].max() * 100,
                row["orders"] / radar_df["orders"].max() * 100,
            ]
            fig_radar.add_trace(go.Scatterpolar(r=vals, theta=["Revenue", "Units", "Orders"],
                                                fill="toself", name=row["region"]))
        fig_radar.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                                polar=dict(bgcolor="rgba(0,0,0,0)"), height=440)
        st.plotly_chart(fig_radar, use_container_width=True)

# ---- TAB 4: Data Quality ----
with tab4:
    st.subheader("🧼 Data Quality & Cleaning Audit")
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Raw Rows", report["raw_rows"])
    q2.metric("Cleaned Rows", report["cleaned_rows"])
    q3.metric("Removed Rows", report["removed_rows"])
    q4.metric("Removal %", f"{report['removed_pct']}%")

    st.markdown("### Filtered Dataset Preview")
    st.dataframe(filtered, use_container_width=True, height=320)

    st.download_button(
        "⬇️ Download Filtered Data (CSV)",
        filtered.to_csv(index=False).encode("utf-8"),
        "filtered_sales.csv",
        "text/csv",
        use_container_width=True
    )

st.markdown("---")
st.caption("⚡ Built with Python · Pandas · Plotly · Streamlit | Zohar Thomas Sibi")

# ==========================================
# LIVE MODE LOOP
# ==========================================
if live_mode:
    time.sleep(2)
    st.rerun()
