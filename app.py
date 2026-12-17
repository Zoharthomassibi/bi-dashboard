import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import timedelta

# ==========================================================
# PAGE CONFIG
# ==========================================================
st.set_page_config(
    page_title="Sales Performance — BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# MINIMAL PROFESSIONAL CSS
# Neutral canvas, single accent, no gradients, no glow
# ==========================================================
st.markdown("""
<style>
    /* System font stack — not Inter */
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    /* Neutral canvas */
    .stApp {
        background-color: #FAFAFA;
    }
    /* Remove Streamlit chrome */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Typography — sentence case, clear hierarchy */
    h1 { font-size: 1.5rem; font-weight: 600; color: #111827; margin-bottom: 0.25rem; }
    h2 { font-size: 1.125rem; font-weight: 600; color: #111827; margin-top: 1.5rem; margin-bottom: 0.5rem; }
    h3 { font-size: 0.875rem; font-weight: 600; color: #6B7280; text-transform: none; letter-spacing: 0; }
    
    /* Metric cards — tight padding, no glow */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        padding: 16px 20px;
    }
    div[data-testid="stMetricLabel"] {
        color: #6B7280 !important;
        font-size: 0.75rem !important;
        font-weight: 500 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #111827 !important;
        font-size: 1.5rem !important;
        font-weight: 600 !important;
        font-variant-numeric: tabular-nums;
    }
    div[data-testid="stMetricDelta"] {
        font-size: 0.75rem !important;
        font-weight: 500 !important;
    }
    
    /* Sidebar — monochrome */
    section[data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }
    
    /* Tables — sentence case headers */
    .stDataFrame th {
        font-weight: 500 !important;
        color: #6B7280 !important;
        text-transform: none !important;
        font-size: 0.75rem !important;
        border-bottom: 1px solid #E5E7EB !important;
    }
    
    /* Tabs — subtle active state */
    button[data-baseweb="tab"] {
        font-weight: 500 !important;
        color: #6B7280 !important;
        font-size: 0.875rem !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #111827 !important;
        border-bottom: 2px solid #111827 !important;
    }
    
    /* Status dots — 6px, inline */
    .status-dot {
        display: inline-block;
        width: 6px;
        height: 6px;
        border-radius: 50%;
        margin-right: 6px;
    }
    .status-green { background: #10B981; }
    .status-red { background: #EF4444; }
    .status-gray { background: #9CA3AF; }
    
    /* No chart chrome */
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
    
    # Cleaning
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
# SIDEBAR — FILTERS
# ==========================================================
st.sidebar.markdown("### Filters")
st.sidebar.markdown("---")

min_date, max_date = df["date"].min(), df["date"].max()
date_range = st.sidebar.date_input("Date range", [min_date, max_date])

regions_sel = st.sidebar.multiselect(
    "Region",
    sorted(df["region"].unique()),
    default=list(df["region"].unique())
)

cats_pool = sorted(df[df["region"].isin(regions_sel)]["category"].unique()) if regions_sel else []
cats_sel = st.sidebar.multiselect("Category", cats_pool, default=cats_pool)

st.sidebar.markdown("---")
st.sidebar.markdown("### Data quality")
st.sidebar.markdown(f"""
- **Clean rows:** {report['cleaned_rows']:,} / {report['raw_rows']:,}
- **Removed:** {report['removed_rows']:,} ({report['removed_pct']}%)
""")

# ==========================================================
# FILTERED DATA
# ==========================================================
mask = (
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1])) &
    (df["region"].isin(regions_sel)) &
    (df["category"].isin(cats_sel))
)
filtered = df[mask].copy()

# ==========================================================
# HEADER — plain, no hype
# ==========================================================
st.markdown("## Sales Performance")
st.markdown(f"**{date_range[0]}** to **{date_range[1]}** · {len(filtered):,} orders")

# ==========================================================
# PRIMARY KPI — ONE metric gets prominence
# ==========================================================
total_rev = filtered["revenue"].sum()
total_units = filtered["units"].sum()
total_orders = len(filtered)
aov = total_rev / total_orders if total_orders else 0

# Prior period comparison (first half vs second half)
mid = len(filtered) // 2
if mid > 0:
    first_half = filtered.iloc[:mid]["revenue"].sum()
    second_half = filtered.iloc[mid:]["revenue"].sum()
    rev_delta = ((second_half - first_half) / first_half * 100) if first_half else 0
else:
    rev_delta = 0

# Primary card — larger, accent border
st.markdown(f"""
<div style="background:#FFFFFF; border:1px solid #E5E7EB; border-left:3px solid #111827; border-radius:8px; padding:20px 24px; margin-bottom:16px;">
    <div style="font-size:0.75rem; color:#6B7280; font-weight:500; margin-bottom:4px;">Total revenue</div>
    <div style="font-size:2rem; font-weight:600; color:#111827; font-variant-numeric:tabular-nums;">Rs. {total_rev:,.0f}</div>
    <div style="font-size:0.75rem; color:{'#10B981' if rev_delta >= 0 else '#EF4444'}; font-weight:500; margin-top:4px;">
        {'▲' if rev_delta >= 0 else '▼'} {abs(rev_delta):.1f}% vs prior period
    </div>
</div>
""", unsafe_allow_html=True)

# Secondary KPIs — smaller, neutral, receding
col1, col2, col3, col4 = st.columns(4)
col1.metric("Orders", f"{total_orders:,}")
col2.metric("Units sold", f"{total_units:,.0f}")
col3.metric("Avg order value", f"Rs. {aov:,.0f}")
col4.metric("Active regions", f"{filtered['region'].nunique()}")

st.markdown("---")

# ==========================================================
# TREND CHART — single series, no legend, context in title
# ==========================================================
st.markdown("### Revenue over time")
daily = filtered.groupby("date", as_index=False)["revenue"].sum().sort_values("date")

if len(daily) >= 2:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily["date"],
        y=daily["revenue"],
        mode="lines",
        line=dict(color="#111827", width=2),
        fill="tozeroy",
        fillcolor="rgba(17,24,39,0.04)",
        hovertemplate="<b>%{x|%b %d}</b><br>Rs. %{y:,.0f}<extra></extra>"
    ))
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FAFAFA",
        plot_bgcolor="#FAFAFA",
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
        xaxis=dict(showgrid=False, showline=True, linecolor="#E5E7EB"),
        yaxis=dict(showgrid=True, gridcolor="#F3F4F6", zeroline=False, tickformat=",.0f"),
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Add at least 2 data points to see the trend.")

# ==========================================================
# TWO-COLUMN: PRODUCT + REGION BREAKDOWN TABLES
# ==========================================================
st.markdown("---")
c1, c2 = st.columns(2)

with c1:
    st.markdown("### Top products by revenue")
    prod = filtered.groupby("product", as_index=False).agg(
        revenue=("revenue", "sum"),
        units=("units", "sum")
    ).sort_values("revenue", ascending=False).head(10)
    prod["revenue"] = prod["revenue"].apply(lambda x: f"Rs. {x:,.0f}")
    prod["units"] = prod["units"].apply(lambda x: f"{x:,.0f}")
    st.dataframe(prod, use_container_width=True, hide_index=True, height=320)

with c2:
    st.markdown("### Regional performance")
    reg = filtered.groupby("region", as_index=False).agg(
        revenue=("revenue", "sum"),
        orders=("date", "count")
    ).sort_values("revenue", ascending=False)
    reg["revenue"] = reg["revenue"].apply(lambda x: f"Rs. {x:,.0f}")
    st.dataframe(reg, use_container_width=True, hide_index=True, height=320)

# ==========================================================
# DRILL-DOWN TABS — summary to detail
# ==========================================================
st.markdown("---")
tab1, tab2, tab3 = st.tabs(["Category detail", "Exception report", "Raw data"])

with tab1:
    st.markdown("### Revenue by category")
    cat = filtered.groupby("category", as_index=False).agg(
        revenue=("revenue", "sum"),
        units=("units", "sum"),
        orders=("date", "count")
    ).sort_values("revenue", ascending=False)
    
    fig_cat = go.Figure()
    fig_cat.add_trace(go.Bar(
        x=cat["category"],
        y=cat["revenue"],
        marker_color="#111827",
        hovertemplate="<b>%{x}</b><br>Rs. %{y:,.0f}<extra></extra>"
    ))
    fig_cat.update_layout(
        template="plotly_white",
        paper_bgcolor="#FAFAFA",
        plot_bgcolor="#FAFAFA",
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
        xaxis=dict(showgrid=False, showline=True, linecolor="#E5E7EB"),
        yaxis=dict(showgrid=True, gridcolor="#F3F4F6", zeroline=False, tickformat=",.0f")
    )
    st.plotly_chart(fig_cat, use_container_width=True)

with tab2:
    st.markdown("### Exception report — revenue outliers")
    if len(filtered) > 2 and filtered["revenue"].std() > 0:
        mean_r = filtered["revenue"].mean()
        std_r = filtered["revenue"].std()
        filtered["z_score"] = (filtered["revenue"] - mean_r) / std_r
        outliers = filtered[filtered["z_score"].abs() > 1.5].sort_values("z_score", ascending=False)
        
        if not outliers.empty:
            st.markdown(f"**{len(outliers)} rows** with Z-score > 1.5")
            display = outliers[["date", "region", "category", "product", "units", "revenue", "z_score"]].copy()
            display["date"] = display["date"].dt.strftime("%b %d, %Y")
            display["revenue"] = display["revenue"].apply(lambda x: f"Rs. {x:,.0f}")
            display["z_score"] = display["z_score"].apply(lambda x: f"{x:.2f}")
            st.dataframe(display, use_container_width=True, hide_index=True, height=300)
        else:
            st.success("No outliers detected in the current filter window.")
    else:
        st.info("Need more data points to calculate outliers.")

with tab3:
    st.markdown("### Raw filtered data")
    st.dataframe(filtered, use_container_width=True, height=320)
    
    st.download_button(
        "Download CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        "sales_filtered.csv",
        "text/csv"
    )
    
    st.markdown("### Data quality audit")
    st.json(report)

st.markdown("---")
st.caption("Built with Python, Pandas, Plotly, and Streamlit")
