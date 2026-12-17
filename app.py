import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import sqlite3
import os
import io
from datetime import timedelta

# ==========================================================
# PAGE CONFIG
# ==========================================================
st.set_page_config(
    page_title="Retail BI — Revenue, Profit, Forecast & Cohorts",
    page_icon="◼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================================
# DESIGN SYSTEM
# ==========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

:root {
    --bg: #0E1117;
    --surface: #151922;
    --surface-2: #1B2029;
    --border: #262C38;
    --text: #E6EAF2;
    --text-muted: #8A93A6;
    --accent: #4C7DFF;
    --green: #2ECC8F;
    --red: #FF5C6C;
    --amber: #F4B740;
}

html, body, [class*="css"] { font-family: 'Inter', system-ui, sans-serif; color: var(--text); }
.stApp { background: var(--bg); }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2.2rem !important; padding-bottom: 3rem !important; max-width: 1440px !important; }

h1, h2, h3 { color: var(--text) !important; font-weight: 600 !important; }
h1 { font-size: 1.5rem !important; letter-spacing: -0.02em; }
h2 { font-size: 1rem !important; margin-top: 1.6rem !important; }
h3 { font-size: 0.75rem !important; color: var(--text-muted) !important; letter-spacing: 0.06em; text-transform: uppercase; font-weight: 600 !important; }

div[data-testid="stMetric"] {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 10px; padding: 16px 18px;
}
div[data-testid="stMetricLabel"] { color: var(--text-muted) !important; font-size: 0.75rem !important; }
div[data-testid="stMetricValue"] {
    color: var(--text) !important; font-family: 'JetBrains Mono', monospace !important;
    font-size: 1.4rem !important; font-weight: 600 !important; font-variant-numeric: tabular-nums;
}
div[data-testid="stMetricDelta"] { font-family: 'JetBrains Mono', monospace !important; font-size: 0.75rem !important; }

button[data-baseweb="tab"] { background: transparent !important; color: var(--text-muted) !important; font-weight: 500 !important; font-size: 0.8125rem !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--text) !important; border-bottom: 2px solid var(--accent) !important; }

section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }

.strip {
    display: flex; gap: 28px; align-items: center;
    padding: 10px 0 14px 0; border-bottom: 1px solid var(--border);
    margin-bottom: 24px; font-size: 0.8125rem; color: var(--text-muted);
    font-family: 'JetBrains Mono', monospace;
}
.strip .dot { display:inline-block; width:6px; height:6px; border-radius:50%; margin-right:6px; }
.dot-green { background: var(--green); }
.dot-amber { background: var(--amber); }
.dot-red { background: var(--red); }

.section-cap { color: var(--text-muted); font-size: 0.75rem; margin-top: -6px; margin-bottom: 8px; }

.primary-card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 22px 24px; }
.primary-label { font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--text-muted); font-weight: 600; }
.primary-value { font-family: 'JetBrains Mono', monospace; font-size: 2.4rem; font-weight: 600; color: var(--text); margin-top: 6px; font-variant-numeric: tabular-nums; }
.primary-delta { font-family: 'JetBrains Mono', monospace; font-size: 0.8125rem; margin-top: 6px; }
.delta-pos { color: var(--green); }
.delta-neg { color: var(--red); }
.delta-sub { color: var(--text-muted); margin-left: 8px; }

.qbar { background: var(--surface-2); height: 6px; border-radius: 3px; overflow: hidden; margin-top: 6px; }
.qbar > div { background: var(--accent); height: 100%; }

.js-plotly-plot .plotly .modebar { display:none !important; }

.stDataFrame thead tr th { background: var(--surface) !important; color: var(--text-muted) !important; font-weight: 600 !important; font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.04em; border-bottom: 1px solid var(--border) !important; }
.stDataFrame tbody tr td { border-bottom: 1px solid var(--border) !important; font-family: 'JetBrains Mono', monospace; font-size: 0.8125rem !important; }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# SQLITE BACKEND (matches resume SQL claim)
# ==========================================================
@st.cache_resource
def init_db(csv_path="data/sales.csv", db_path="data/sales.db"):
    if not os.path.exists("data"):
        os.makedirs("data")
    if not os.path.exists(db_path):
        df0 = pd.read_csv(csv_path)
        conn = sqlite3.connect(db_path)
        df0.to_sql("sales", conn, if_exists="replace", index=False)
        conn.close()
    return db_path

db_path = init_db()

@st.cache_data
def load_and_clean(db_path):
    conn = sqlite3.connect(db_path)
    raw = pd.read_sql("SELECT COUNT(*) AS n FROM sales", conn).iloc[0]["n"]

    df = pd.read_sql("SELECT * FROM sales", conn)
    conn.close()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "revenue"])
    for col in ["units", "revenue", "cost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df = df.drop_duplicates()

    df["profit"] = df["revenue"] - df["cost"]
    df["margin_pct"] = np.where(df["revenue"] > 0, df["profit"] / df["revenue"] * 100, 0)

    report = {
        "raw_rows": int(raw),
        "clean_rows": len(df),
        "removed_rows": int(raw) - len(df),
        "removed_pct": round((int(raw) - len(df)) / int(raw) * 100, 2) if raw else 0,
    }
    return df, report

df, report = load_and_clean(db_path)

# City coordinates for map
CITY_COORDS = {
    "Mumbai": (19.0760, 72.8777),
    "Bengaluru": (12.9716, 77.5946),
    "Delhi": (28.6139, 77.2090),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
    "Pune": (18.5204, 73.8567),
}

# ==========================================================
# SIDEBAR
# ==========================================================
with st.sidebar:
    st.markdown("### Filters")
    min_d, max_d = df["date"].min(), df["date"].max()
    date_range = st.date_input("Period", [min_d, max_d])
    regions = st.multiselect("Region", sorted(df["region"].unique()), default=list(df["region"].unique()))
    cats_pool = sorted(df[df["region"].isin(regions)]["category"].unique()) if regions else []
    cats = st.multiselect("Category", cats_pool, default=cats_pool)
    products = st.multiselect("Product", sorted(df["product"].unique()), default=sorted(df["product"].unique()))

    st.markdown("---")
    st.markdown("### Forecast assumptions")
    target_growth = st.slider("Target growth vs prior month (%)", -10, 40, 10, 1)
    margin_buffer = st.slider("Cost inflation assumption (%)", 0, 25, 5, 1)

    st.markdown("---")
    st.markdown("### Data quality")
    st.markdown(f"**{report['clean_rows']}** / {report['raw_rows']} rows used")
    pct = 100 - report["removed_pct"]
    st.markdown(f'<div class="qbar"><div style="width:{pct}%"></div></div>', unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:0.72rem;color:#8A93A6;margin-top:6px;'>Cleanliness {pct:.1f}%</div>", unsafe_allow_html=True)

# filter
mask = (
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1])) &
    (df["region"].isin(regions)) &
    (df["category"].isin(cats)) &
    (df["product"].isin(products))
)
d = df[mask].copy()

# ==========================================================
# HEADER
# ==========================================================
span_days = (pd.to_datetime(date_range[1]) - pd.to_datetime(date_range[0])).days + 1
st.markdown(f"""
<div style="display:flex;justify-content:space-between;align-items:flex-end;">
  <div>
    <div style="font-size:0.72rem;letter-spacing:0.08em;text-transform:uppercase;color:#8A93A6;font-weight:600;">Retail Analytics</div>
    <h1 style="margin:2px 0 0 0;">Revenue, Profit, Forecast &amp; Cohorts</h1>
  </div>
</div>
<div class="strip">
  <span><span class="dot dot-green"></span>{len(d):,} orders</span>
  <span><span class="dot dot-amber"></span>{d['city'].nunique()} cities</span>
  <span><span class="dot dot-red"></span>{d['product'].nunique()} products</span>
  <span>{span_days} days · {date_range[0]} → {date_range[1]}</span>
</div>
""", unsafe_allow_html=True)

# ==========================================================
# PERIOD OVER PERIOD
# ==========================================================
end_d = pd.to_datetime(date_range[1])
start_d = pd.to_datetime(date_range[0])
prev_end = start_d - timedelta(days=1)
prev_start = prev_end - timedelta(days=span_days - 1)

prev_mask = (
    (df["date"] >= prev_start) & (df["date"] <= prev_end) &
    (df["region"].isin(regions)) & (df["category"].isin(cats)) &
    (df["product"].isin(products))
)
prev = df[prev_mask]

def pct_delta(curr, prior):
    if prior == 0 or pd.isna(prior): return None
    return (curr - prior) / abs(prior) * 100

total_rev = d["revenue"].sum()
total_profit = d["profit"].sum()
total_orders = len(d)
aov = total_rev / total_orders if total_orders else 0
margin = total_profit / total_rev * 100 if total_rev else 0

rev_delta = pct_delta(total_rev, prev["revenue"].sum())
profit_delta = pct_delta(total_profit, prev["profit"].sum())

# ==========================================================
# KPI ROW
# ==========================================================
c_p, c_1, c_2, c_3, c_4 = st.columns([1.7, 1, 1, 1, 1])
with c_p:
    d_txt = "—" if rev_delta is None else f"{'+' if rev_delta>=0 else ''}{rev_delta:.1f}%"
    cls = "delta-pos" if (rev_delta or 0) >= 0 else "delta-neg"
    st.markdown(f"""
    <div class="primary-card">
      <div class="primary-label">Total revenue</div>
      <div class="primary-value">₹ {total_rev:,.0f}</div>
      <div class="primary-delta {cls}">{d_txt} <span class="delta-sub">vs prior {span_days}d</span></div>
    </div>
    """, unsafe_allow_html=True)
with c_1:
    pd_txt = "—" if profit_delta is None else f"{'+' if profit_delta>=0 else ''}{profit_delta:.1f}%"
    st.metric("Profit", f"₹ {total_profit:,.0f}", pd_txt)
with c_2:
    st.metric("Margin", f"{margin:.1f}%")
with c_3:
    st.metric("Orders", f"{total_orders:,}")
with c_4:
    st.metric("Avg order", f"₹ {aov:,.0f}")

# ==========================================================
# ROW 2 — TREND + FORECAST BAND + MIX
# ==========================================================
c1, c2 = st.columns([2, 1])
with c1:
    st.markdown("### Revenue trend, target pace & 14-day forecast")
    st.markdown(f'<div class="section-cap">Target assumes {target_growth}% growth vs prior month. Forecast uses linear regression ±1σ.</div>', unsafe_allow_html=True)
    daily = d.groupby("date", as_index=False)["revenue"].sum().sort_values("date")
    if len(daily) >= 3:
        x = np.arange(len(daily))
        slope, intercept = np.polyfit(x, daily["revenue"].values, 1)
        future_x = np.arange(len(daily), len(daily) + 14)
        future_dates = pd.date_range(daily["date"].max() + timedelta(days=1), periods=14)
        future = slope * future_x + intercept
        resid = daily["revenue"].values - (slope * x + intercept)
        sigma = resid.std()

        target_total = total_rev * (1 + target_growth / 100)
        daily["target_pace"] = np.linspace(target_total / len(daily), target_total, len(daily))

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(future_dates) + list(future_dates)[::-1],
            y=list(future + sigma) + list(future - sigma)[::-1],
            fill="toself", fillcolor="rgba(76,125,255,0.10)",
            line=dict(color="rgba(0,0,0,0)"), hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["revenue"], mode="lines", name="Actual",
            line=dict(color="#4C7DFF", width=2.2),
            hovertemplate="%{x|%b %d}<br>₹ %{y:,.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=future_dates, y=future, mode="lines", name="Forecast (±1σ)",
            line=dict(color="#2ECC8F", width=2, dash="dash"),
            hovertemplate="%{x|%b %d}<br>₹ %{y:,.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=daily["date"], y=daily["target_pace"], mode="lines", name="Target pace",
            line=dict(color="#F4B740", width=1.5, dash="dot"),
            hovertemplate="%{x|%b %d}<br>₹ %{y:,.0f}<extra></extra>"))
        fig.update_layout(
            template="plotly_dark", paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
            font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
            height=340, margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)),
            xaxis=dict(showgrid=False, showline=True, linecolor="#262C38"),
            yaxis=dict(showgrid=True, gridcolor="#1B2029", zeroline=False, tickformat=",.0f"),
            hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need at least 3 data points for forecast.")

with c2:
    st.markdown("### Category mix")
    cat_mix = d.groupby("category")["revenue"].sum().reset_index().sort_values("revenue", ascending=False)
    fig_d = go.Figure(go.Pie(
        labels=cat_mix["category"], values=cat_mix["revenue"], hole=0.62,
        marker=dict(colors=["#4C7DFF", "#2ECC8F", "#F4B740", "#B18CFF", "#FF7A8A"]),
        textinfo="none",
        hovertemplate="%{label}<br>₹ %{value:,.0f}<extra></extra>"))
    fig_d.update_layout(template="plotly_dark", paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
        font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
        height=240, margin=dict(l=10, r=10, t=10, b=10), showlegend=False)
    st.plotly_chart(fig_d, use_container_width=True)
    legend_html = "".join([
        f"<div style='display:flex;justify-content:space-between;font-size:0.75rem;font-family:JetBrains Mono;color:#C7D0E4;margin-top:4px;'>"
        f"<span><span style='display:inline-block;width:8px;height:8px;border-radius:2px;background:{c};margin-right:6px;'></span>{cat}</span>"
        f"<span>₹ {val:,.0f}</span></div>"
        for cat, val, c in zip(cat_mix["category"], cat_mix["revenue"], ["#4C7DFF","#2ECC8F","#F4B740","#B18CFF","#FF7A8A"])
    ])
    st.markdown(legend_html, unsafe_allow_html=True)

# ==========================================================
# ROW 3 — MAP + STOCK MOVERS
# ==========================================================
c3, c4 = st.columns([1.3, 1])
with c3:
    st.markdown("### Revenue by city (geographic)")
    map_df = d.groupby("city").agg(revenue=("revenue","sum"), orders=("date","count")).reset_index()
    map_df["lat"] = map_df["city"].map(lambda x: CITY_COORDS.get(x, (0,0))[0])
    map_df["lon"] = map_df["city"].map(lambda x: CITY_COORDS.get(x, (0,0))[1])

    fig_map = go.Figure(go.Scattermapbox(
        lat=map_df["lat"], lon=map_df["lon"],
        mode="markers",
        marker=go.scattermapbox.Marker(
            size=map_df["revenue"] / map_df["revenue"].max() * 55 + 15,
            color=map_df["revenue"],
            colorscale=[[0, "#1B2029"], [1, "#4C7DFF"]],
            showscale=False,
            opacity=0.85),
        text=map_df["city"],
        customdata=map_df[["revenue","orders"]].values,
        hovertemplate="<b>%{text}</b><br>Revenue: ₹ %{customdata[0]:,.0f}<br>Orders: %{customdata[1]}<extra></extra>"))
    fig_map.update_layout(
        mapbox=dict(style="carto-darkmatter", center=dict(lat=21, lon=79), zoom=4.2),
        template="plotly_dark", paper_bgcolor="#0E1117",
        height=340, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
    st.plotly_chart(fig_map, use_container_width=True)

with c4:
    st.markdown("### Top product movers (revenue)")
    movers = d.groupby("product").agg(revenue=("revenue","sum"), profit=("profit","sum")).reset_index()
    movers = movers.sort_values("revenue", ascending=False).head(8)
    fig_mov = go.Figure(go.Bar(
        y=movers["product"], x=movers["revenue"], orientation="h",
        marker_color="#4C7DFF",
        text=[f"₹{v/1000:,.0f}K" for v in movers["revenue"]],
        textposition="outside",
        hovertemplate="%{y}<br>₹ %{x:,.0f}<extra></extra>"))
    fig_mov.update_layout(template="plotly_dark", paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
        font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
        height=340, margin=dict(l=10, r=40, t=10, b=10), showlegend=False,
        xaxis=dict(showgrid=True, gridcolor="#1B2029", tickformat=",.0f"),
        yaxis=dict(showgrid=False, autorange="reversed"))
    st.plotly_chart(fig_mov, use_container_width=True)

# ==========================================================
# ROW 4 — TABS
# ==========================================================
st.markdown("---")
t1, t2, t3, t4, t5 = st.tabs([
    "Product detail", "Cohort retention", "Exceptions", "P&L summary", "Raw data & SQL"
])

# TAB 1 — product detail
with t1:
    prod = d.groupby("product", as_index=False).agg(
        sku=("sku","first"),
        stock_ticker=("stock_ticker","first"),
        revenue=("revenue","sum"),
        cost=("cost","sum"),
        profit=("profit","sum"),
        units=("units","sum"),
        orders=("date","count"))
    prod["margin_%"] = np.where(prod["revenue"]>0, prod["profit"]/prod["revenue"]*100, 0)
    prod = prod.sort_values("revenue", ascending=False)
    for c in ["revenue","cost","profit"]:
        prod[c] = prod[c].map(lambda x: f"₹ {x:,.0f}")
    prod["units"] = prod["units"].map(lambda x: f"{x:,.0f}")
    prod["margin_%"] = prod["margin_%"].map(lambda x: f"{x:.1f}%")
    st.dataframe(prod, use_container_width=True, hide_index=True, height=340)

# TAB 2 — cohort retention
with t2:
    st.markdown("### Cohort retention — customers active by first-purchase month")
    if "customer_id" in d.columns and d["customer_id"].notna().any():
        coh = d.copy()
        coh["order_month"] = coh["date"].dt.to_period("M").astype(str)
        coh["cohort"] = coh.groupby("customer_id")["order_month"].transform("min")
        # months since cohort start
        cohort_dt = pd.to_datetime(coh["cohort"] + "-01")
        order_dt = pd.to_datetime(coh["order_month"] + "-01")
        coh["month_index"] = ((order_dt.dt.year - cohort_dt.dt.year) * 12
                             + (order_dt.dt.month - cohort_dt.dt.month))
        matrix = coh.groupby(["cohort","month_index"])["customer_id"].nunique().unstack(fill_value=0)
        # normalize by cohort size
        sizes = matrix[0] if 0 in matrix.columns else matrix.sum(axis=1)
        retention = matrix.div(sizes.replace(0, np.nan), axis=0) * 100

        fig_heat = go.Figure(go.Heatmap(
            z=retention.values, x=retention.columns, y=retention.index,
            colorscale=[[0, "#1B2029"], [0.5, "#4C7DFF"], [1, "#2ECC8F"]],
            text=np.round(retention.values, 0),
            texttemplate="%{text}",
            hovertemplate="Cohort %{y}<br>Month +%{x}<br>Retention: %{z:.1f}%<extra></extra>",
            showscale=True,
            colorbar=dict(tickfont=dict(color="#8A93A6"), outlinewidth=0)))
        fig_heat.update_layout(template="plotly_dark", paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
            font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
            height=340, margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(title="Months since first purchase", showgrid=False),
            yaxis=dict(title="Cohort month", showgrid=False, autorange="reversed"))
        st.plotly_chart(fig_heat, use_container_width=True)
        st.caption("Values shown as % of cohort still active in that month.")
    else:
        st.info("No customer_id column found — cohort analysis unavailable.")

# TAB 3 — exceptions
with t3:
    if len(d) > 2 and d["revenue"].std() > 0:
        d["z"] = (d["revenue"] - d["revenue"].mean()) / d["revenue"].std()
        ex = d[d["z"].abs() > 1.5].sort_values("z", ascending=False).copy()
        if not ex.empty:
            ex["date"] = ex["date"].dt.strftime("%b %d, %Y")
            ex["revenue"] = ex["revenue"].map(lambda x: f"₹ {x:,.0f}")
            ex["profit"] = ex["profit"].map(lambda x: f"₹ {x:,.0f}")
            ex["z"] = ex["z"].map(lambda x: f"{x:.2f}")
            st.markdown(f"**{len(ex)}** rows outside Z ±1.5")
            st.dataframe(ex[["date","city","category","product","units","revenue","profit","z"]],
                         use_container_width=True, hide_index=True, height=300)
        else:
            st.success("No outliers in current filter.")
    else:
        st.info("Not enough data to compute outliers.")

# TAB 4 — P&L summary
with t4:
    st.markdown("### Profit & Loss summary by category")
    pnl = d.groupby("category").agg(revenue=("revenue","sum"), cost=("cost","sum"),
        profit=("profit","sum"), units=("units","sum")).reset_index()
    pnl["margin_%"] = np.where(pnl["revenue"]>0, pnl["profit"]/pnl["revenue"]*100, 0)
    total_row = pd.DataFrame([{
        "category": "Total",
        "revenue": pnl["revenue"].sum(),
        "cost": pnl["cost"].sum(),
        "profit": pnl["profit"].sum(),
        "units": pnl["units"].sum(),
        "margin_%": (pnl["profit"].sum()/pnl["revenue"].sum()*100) if pnl["revenue"].sum() else 0
    }])
    pnl_full = pd.concat([pnl, total_row], ignore_index=True)
    for c in ["revenue","cost","profit"]:
        pnl_full[c] = pnl_full[c].map(lambda x: f"₹ {x:,.0f}")
    pnl_full["units"] = pnl_full["units"].map(lambda x: f"{x:,.0f}")
    pnl_full["margin_%"] = pnl_full["margin_%"].map(lambda x: f"{x:.1f}%")
    st.dataframe(pnl_full, use_container_width=True, hide_index=True, height=260)

    # Excel multi-sheet export
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pnl.to_excel(writer, sheet_name="P&L", index=False)
        d.to_excel(writer, sheet_name="Detail", index=False)
        if "z" in d.columns:
            d[d["z"].abs() > 1.5].to_excel(writer, sheet_name="Exceptions", index=False)
    st.download_button(
        "⬇️ Download full Excel report (P&L + Detail + Exceptions)",
        data=output.getvalue(),
        file_name="retail_bi_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# TAB 5 — raw + SQL
with t5:
    st.markdown("### Raw filtered data")
    st.dataframe(d, use_container_width=True, height=300)
    st.download_button("⬇️ Download CSV", d.to_csv(index=False).encode("utf-8"),
                       "sales_filtered.csv", "text/csv")

    st.markdown("### SQL query against backend (SQLite)")
    st.caption("The dataset is stored in SQLite at data/sales.db. Run any query below.")
    default_sql = "SELECT city, SUM(revenue) AS total_revenue, SUM(profit) AS total_profit FROM sales GROUP BY city ORDER BY total_revenue DESC;"
    user_sql = st.text_area("SQL", value=default_sql, height=100)
    if st.button("Run query"):
        try:
            conn = sqlite3.connect(db_path)
            res = pd.read_sql(user_sql, conn)
            conn.close()
            st.dataframe(res, use_container_width=True)
        except Exception as e:
            st.error(f"Query error: {e}")

st.markdown("---")
st.caption("Python · Pandas · Plotly · SQLite · Streamlit · OpenPyXL")
