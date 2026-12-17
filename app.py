import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta
import time
import random

# ==========================================================
# PAGE CONFIG
# ==========================================================
st.set_page_config(
    page_title="⚡ NEXUS BI — Command Center",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# INJECT CUSTOM CSS (Cyberpunk / Glassmorphic / Neon)
# ==========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800;900&family=JetBrains+Mono:wght@400;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(99, 102, 241, 0.20), transparent 40%),
        radial-gradient(circle at 85% 80%, rgba(236, 72, 153, 0.16), transparent 45%),
        radial-gradient(circle at 50% 50%, rgba(34, 211, 238, 0.08), transparent 60%),
        #05060f;
    color: #e2e8f0;
}

/* Hide default header/footer for full immersion */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* ---------- Ticker ---------- */
.ticker-wrap {
    width: 100%;
    overflow: hidden;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 8px 0;
    margin-bottom: 18px;
}
.ticker {
    display: inline-block;
    white-space: nowrap;
    animation: tickerMove 28s linear infinite;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    color: #94a3b8;
}
.ticker span { margin-right: 42px; }
.ticker b { color: #38bdf8; }
@keyframes tickerMove {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}

/* ---------- Hero ---------- */
.hero-box {
    background: linear-gradient(135deg, rgba(99,102,241,0.18), rgba(236,72,153,0.12));
    border: 1px solid rgba(148,163,184,0.2);
    border-radius: 22px;
    padding: 28px 34px;
    margin-bottom: 22px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
}
.hero-box::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: conic-gradient(from 0deg, transparent, rgba(56,189,248,0.15), transparent 30%);
    animation: rotateGlow 8s linear infinite;
}
@keyframes rotateGlow {
    100% { transform: rotate(360deg); }
}
.hero-content { position: relative; z-index: 2; }
.hero-title {
    font-size: 2.4rem;
    font-weight: 900;
    background: linear-gradient(90deg, #38bdf8, #a78bfa, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    letter-spacing: -1px;
}
.hero-sub {
    color: #94a3b8;
    font-size: 0.98rem;
    margin-top: 6px;
}

/* Pulse dot */
.pulse-dot {
    display: inline-block;
    width: 9px; height: 9px;
    background: #22c55e;
    border-radius: 50%;
    margin-right: 6px;
    box-shadow: 0 0 0 0 rgba(34,197,94,0.7);
    animation: pulseAnim 1.6s infinite;
}
@keyframes pulseAnim {
    0% { box-shadow: 0 0 0 0 rgba(34,197,94,0.7); }
    70% { box-shadow: 0 0 0 10px rgba(34,197,94,0); }
    100% { box-shadow: 0 0 0 0 rgba(34,197,94,0); }
}

/* ---------- KPI Card ---------- */
.kpi-card {
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 18px;
    padding: 18px 20px;
    backdrop-filter: blur(14px);
    transition: all 0.28s ease;
    position: relative;
    overflow: hidden;
}
.kpi-card:hover {
    transform: translateY(-4px);
    border-color: rgba(56,189,248,0.45);
    box-shadow: 0 16px 42px rgba(56,189,248,0.18);
}
.kpi-label {
    font-size: 0.72rem;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: #7dd3fc;
    font-weight: 700;
}
.kpi-value {
    font-size: 1.75rem;
    font-weight: 900;
    color: #f8fafc;
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
}
.kpi-delta-up {
    color: #4ade80;
    font-size: 0.8rem;
    font-weight: 700;
}
.kpi-delta-down {
    color: #fb7185;
    font-size: 0.8rem;
    font-weight: 700;
}

/* ---------- Alert Feed ---------- */
.alert-item {
    background: rgba(255,255,255,0.03);
    border-left: 3px solid #38bdf8;
    padding: 10px 14px;
    border-radius: 8px;
    margin-bottom: 8px;
    font-size: 0.87rem;
    color: #cbd5e1;
}
.alert-warn { border-left-color: #fbbf24; color: #fde68a; }
.alert-danger { border-left-color: #fb7185; color: #fecdd3; }
.alert-success { border-left-color: #4ade80; color: #bbf7d0; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: rgba(6, 8, 20, 0.92);
    border-right: 1px solid rgba(255,255,255,0.07);
}

/* Tabs styling */
button[data-baseweb="tab"] {
    background: transparent !important;
    color: #94a3b8 !important;
    font-weight: 700 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #38bdf8 !important;
    border-bottom: 2px solid #38bdf8 !important;
}

/* Plotly transparent */
.js-plotly-plot .plotly .modebar { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# DATA PIPELINE
# ==========================================================
@st.cache_data
def load_and_clean(path="data/sales.csv"):
    df = pd.read_csv(path)
    raw_rows = len(df)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "revenue"])
    df["units"] = pd.to_numeric(df["units"], errors="coerce").fillna(0)
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    df = df.drop_duplicates()
    report = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "removed_rows": raw_rows - len(df),
        "removed_pct": round((raw_rows - len(df)) / raw_rows * 100, 2) if raw_rows else 0,
    }
    return df, report

df, report = load_and_clean()

# ==========================================================
# SIDEBAR
# ==========================================================
st.sidebar.markdown("## ⚡ NEXUS Control")
st.sidebar.markdown("---")

live_mode = st.sidebar.toggle("🔴 Live Stream Mode", value=False)
st.sidebar.caption("Streams simulated real-time orders every ~1.5s.")

min_date, max_date = df["date"].min(), df["date"].max()
date_range = st.sidebar.date_input("📅 Date Range", [min_date, max_date])

regions_sel = st.sidebar.multiselect("🌍 Regions", sorted(df["region"].unique()), default=list(df["region"].unique()))
cats_pool = sorted(df[df["region"].isin(regions_sel)]["category"].unique()) if regions_sel else []
cats_sel = st.sidebar.multiselect("🗂️ Categories", cats_pool, default=cats_pool)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🧪 What-If Simulator")
price_mult = st.sidebar.slider("💲 Price Multiplier", 0.5, 2.0, 1.0, 0.05)
demand_mult = st.sidebar.slider("📈 Demand Multiplier", 0.5, 2.0, 1.0, 0.05)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🧼 Data Health")
st.sidebar.progress(min(1.0, report["cleaned_rows"] / max(1, report["raw_rows"])))
st.sidebar.caption(f"{report['cleaned_rows']} clean rows / {report['raw_rows']} raw")

# ==========================================================
# FILTER
# ==========================================================
mask = (
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1])) &
    (df["region"].isin(regions_sel)) &
    (df["category"].isin(cats_sel))
)
filtered = df[mask].copy()

# Apply What-If multipliers (for the "projected" view)
filtered["proj_revenue"] = filtered["revenue"] * price_mult * demand_mult
filtered["proj_units"] = (filtered["units"] * demand_mult).round()

# Live mode: append 1 simulated row
if live_mode and not filtered.empty:
    last = filtered.iloc[-1].copy()
    last["date"] = last["date"] + timedelta(days=1)
    last["units"] = max(1, int(last["units"] * random.uniform(0.8, 1.3)))
    last["revenue"] = int(last["revenue"] * random.uniform(0.85, 1.25))
    last["proj_revenue"] = last["revenue"] * price_mult * demand_mult
    last["proj_units"] = last["units"] * demand_mult
    filtered = pd.concat([filtered, pd.DataFrame([last])], ignore_index=True)

# ==========================================================
# TICKER BAR
# ==========================================================
total_rev = filtered["revenue"].sum()
total_units = filtered["units"].sum()
total_orders = len(filtered)
aov = total_rev / total_orders if total_orders else 0
top_region = filtered.groupby("region")["revenue"].sum().idxmax() if not filtered.empty else "—"
top_product = filtered.groupby("product")["revenue"].sum().idxmax() if not filtered.empty else "—"

ticker_items = [
    f"<b>REVENUE</b> Rs.{total_rev:,.0f}",
    f"<b>ORDERS</b> {total_orders}",
    f"<b>UNITS</b> {total_units:,.0f}",
    f"<b>AOV</b> Rs.{aov:,.0f}",
    f"<b>TOP REGION</b> {top_region}",
    f"<b>TOP PRODUCT</b> {top_product}",
    f"<b>DATA HEALTH</b> {100 - report['removed_pct']:.1f}%",
]
ticker_html = "".join(f"<span>{item}</span>" for item in ticker_items * 2)
st.markdown(f'<div class="ticker-wrap"><div class="ticker">{ticker_html}</div></div>', unsafe_allow_html=True)

# ==========================================================
# HERO
# ==========================================================
status = '<span class="pulse-dot"></span><b style="color:#4ade80;">LIVE STREAM ACTIVE</b>' if live_mode else '<span class="pulse-dot" style="background:#94a3b8;"></span><b style="color:#94a3b8;">SNAPSHOT MODE</b>'
st.markdown(f"""
<div class="hero-box">
  <div class="hero-content">
    <p class="hero-title">⚡ NEXUS Business Intelligence</p>
    <p class="hero-sub">AI-powered cleaning · Real-time forecasting · Anomaly radar · What-if simulator</p>
    <div style="margin-top:14px; font-size:0.85rem; color:#cbd5e1;">{status} &nbsp;|&nbsp; Window: {date_range[0]} → {date_range[1]} &nbsp;|&nbsp; Rows: {len(filtered)}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ==========================================================
# AI EXECUTIVE SUMMARY
# ==========================================================
if not filtered.empty:
    best_day = filtered.groupby("date")["revenue"].sum().idxmax().strftime("%b %d, %Y")
    worst_day = filtered.groupby("date")["revenue"].sum().idxmin().strftime("%b %d, %Y")
    growth = 0
    if len(filtered) > 4:
        half = len(filtered) // 2
        first = filtered.iloc[:half]["revenue"].sum()
        second = filtered.iloc[half:]["revenue"].sum()
        growth = ((second - first) / first * 100) if first else 0
    ai_text = f"""
    📌 **AI Executive Summary:** Revenue is led by **{top_region}**, with **{top_product}** as the top-grossing product.
    Peak performance occurred on **{best_day}**, while the lowest sales day was **{worst_day}**.
    Second-half momentum is **{growth:+.1f}%** compared to the first half.
    Projected revenue under current What-If settings: **Rs. {filtered['proj_revenue'].sum():,.0f}**.
    """
    st.info(ai_text)

# ==========================================================
# KPI CARDS (Custom HTML for glow)
# ==========================================================
def kpi_card(label, value, delta=None, color="#38bdf8"):
    delta_html = ""
    if delta is not None:
        cls = "kpi-delta-up" if delta >= 0 else "kpi-delta-down"
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = f'<div class="{cls}">{arrow} {abs(delta):.1f}%</div>'
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color:{color}">{value}</div>
        {delta_html}
    </div>
    """

growth_delta = growth if not filtered.empty else 0
k1, k2, k3, k4, k5 = st.columns(5)
k1.markdown(kpi_card("💰 Total Revenue", f"Rs.{total_rev:,.0f}", growth_delta, "#38bdf8"), unsafe_allow_html=True)
k2.markdown(kpi_card("🧾 Orders", f"{total_orders:,}", None, "#a78bfa"), unsafe_allow_html=True)
k3.markdown(kpi_card("📦 Units Sold", f"{total_units:,.0f}", None, "#f472b6"), unsafe_allow_html=True)
k4.markdown(kpi_card("🧮 Avg Order Value", f"Rs.{aov:,.0f}", None, "#4ade80"), unsafe_allow_html=True)
k5.markdown(kpi_card("🔮 Projected Rev", f"Rs.{filtered['proj_revenue'].sum():,.0f}", None, "#fbbf24"), unsafe_allow_html=True)

st.markdown("---")

# ==========================================================
# ALERT FEED + LEADERBOARD + MAIN CHARTS
# ==========================================================
left_col, mid_col = st.columns([1, 2])

with left_col:
    st.markdown("### 🔔 Live Alert Feed")
    if filtered.empty:
        st.write("No data in current filter.")
    else:
        # Z-score anomalies
        mean_rev = filtered["revenue"].mean()
        std_rev = filtered["revenue"].std()
        anomalies = filtered[np.abs((filtered["revenue"] - mean_rev) / (std_rev if std_rev else 1)) > 1.5]
        if len(anomalies) > 0:
            st.markdown(f'<div class="alert-item alert-danger">🚨 <b>{len(anomalies)} anomalies</b> detected above Z-score 1.5.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="alert-item alert-success">✅ <b>{top_product}</b> is the top-grossing product.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="alert-item">📍 <b>{top_region}</b> leads regional revenue.</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="alert-item alert-warn">🧼 Removed {report["removed_rows"]} messy rows ({report["removed_pct"]}%).</div>', unsafe_allow_html=True)

    st.markdown("### 🏆 Region Leaderboard")
    reg_lb = filtered.groupby("region")["revenue"].sum().sort_values(ascending=False).reset_index()
    for i, row in reg_lb.iterrows():
        medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "▫️"
        st.markdown(f"{medal} **{row['region']}** — Rs.{row['revenue']:,.0f}")

with mid_col:
    st.markdown("### 📈 Revenue Trend + 7-Day Forecast")
    daily = filtered.groupby("date", as_index=False)["revenue"].sum().sort_values("date")
    if len(daily) >= 2:
        x = np.arange(len(daily))
        slope, intercept = np.polyfit(x, daily["revenue"].values, 1)
        fx = np.arange(len(daily), len(daily) + 7)
        fdates = pd.date_range(daily["date"].max() + timedelta(days=1), periods=7)
        frev = slope * fx + intercept

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily["date"], y=daily["revenue"], mode="lines+markers", name="Actual",
            line=dict(color="#38bdf8", width=3),
            fill="tozeroy", fillcolor="rgba(56,189,248,0.12)",
            hovertemplate="<b>%{x|%b %d}</b><br>Revenue: Rs.%{y:,.0f}<extra></extra>"
        ))
        fig.add_trace(go.Scatter(
            x=fdates, y=frev, mode="lines+markers", name="Forecast",
            line=dict(color="#f472b6", width=3, dash="dash"),
            hovertemplate="<b>%{x|%b %d}</b><br>Forecast: Rs.%{y:,.0f}<extra></extra>"
        ))
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified",
            height=420,
            margin=dict(l=10, r=10, t=30, b=10),
            legend=dict(orientation="h", y=1.08)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need at least 2 data points for the forecast.")

# ==========================================================
# 2-COLUMN SECONDARY CHARTS
# ==========================================================
st.markdown("---")
c1, c2 = st.columns(2)

with c1:
    st.markdown("### 🌐 Revenue by Category")
    cat = filtered.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    fig_cat = px.bar(cat, x="category", y="revenue", color="category",
                     color_discrete_sequence=px.colors.qualitative.Set3)
    fig_cat.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=360)
    st.plotly_chart(fig_cat, use_container_width=True)

with c2:
    st.markdown("### 🚨 Anomaly Scatter (Size = Units)")
    if len(filtered) > 2:
        mean_r = filtered["revenue"].mean()
        std_r = filtered["revenue"].std() if filtered["revenue"].std() else 1
        filtered["is_anomaly"] = np.abs((filtered["revenue"] - mean_r) / std_r) > 1.5
        fig_an = px.scatter(
            filtered, x="date", y="revenue", color="is_anomaly", size="units",
            color_discrete_map={True: "#fb7185", False: "#38bdf8"},
            hover_data=["region", "category", "product"]
        )
        fig_an.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=360)
        st.plotly_chart(fig_an, use_container_width=True)

# ==========================================================
# DEEP BREAKDOWN TABS
# ==========================================================
st.markdown("---")
tab_sun, tab_radar, tab_data = st.tabs(["🌞 Sunburst Hierarchy", "🕸️ Regional Radar", "📋 Raw Data & Export"])

with tab_sun:
    if not filtered.empty:
        fig_sun = px.sunburst(filtered, path=["region", "category", "product"], values="revenue", color="revenue", color_continuous_scale="Plasma")
        fig_sun.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=500)
        st.plotly_chart(fig_sun, use_container_width=True)

with tab_radar:
    radar = filtered.groupby("region").agg(
        revenue=("revenue", "sum"),
        units=("units", "sum"),
        orders=("date", "count")
    ).reset_index()
    if len(radar) >= 2:
        fig_rad = go.Figure()
        for _, row in radar.iterrows():
            vals = [
                row["revenue"] / radar["revenue"].max() * 100,
                row["units"] / radar["units"].max() * 100,
                row["orders"] / radar["orders"].max() * 100,
            ]
            fig_rad.add_trace(go.Scatterpolar(r=vals, theta=["Revenue", "Units", "Orders"], fill="toself", name=row["region"]))
        fig_rad.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", polar=dict(bgcolor="rgba(0,0,0,0)"), height=460)
        st.plotly_chart(fig_rad, use_container_width=True)

with tab_data:
    st.markdown("### 📋 Filtered Dataset")
    st.dataframe(filtered, use_container_width=True, height=320)
    st.download_button(
        "⬇️ Export Filtered CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        "nexus_filtered_sales.csv",
        "text/csv",
        use_container_width=True
    )
    st.markdown("### 🧼 Data Quality Audit")
    st.json(report)

st.markdown("---")
st.caption("⚡ NEXUS BI — Built by Zohar Thomas Sibi · Python · Pandas · Plotly · Streamlit")

# ==========================================================
# LIVE STREAM AUTO-RERUN
# ==========================================================
if live_mode:
    time.sleep(1.5)
    st.rerun()
