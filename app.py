import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# ==========================================================
# PAGE CONFIG
# ==========================================================
st.set_page_config(
    page_title="Sales BI — Revenue & Mix",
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

html, body, [class*="css"] {
    font-family: 'Inter', system-ui, sans-serif;
    color: var(--text);
}

.stApp {
    background: var(--bg);
}

#MainMenu, footer, header { visibility: hidden; }

/* tight vertical rhythm */
.block-container {
    padding-top: 2.2rem !important;
    padding-bottom: 3rem !important;
    max-width: 1340px !important;
}

h1, h2, h3 { color: var(--text) !important; font-weight: 600 !important; }
h1 { font-size: 1.5rem !important; letter-spacing: -0.02em; }
h2 { font-size: 1rem !important; margin-top: 1.6rem !important; }
h3 { font-size: 0.75rem !important; color: var(--text-muted) !important; letter-spacing: 0.06em; text-transform: uppercase; font-weight: 600 !important; }

/* metrics */
div[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 18px;
}
div[data-testid="stMetricLabel"] { color: var(--text-muted) !important; font-size: 0.75rem !important; }
div[data-testid="stMetricValue"] {
    color: var(--text) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 1.4rem !important;
    font-weight: 600 !important;
    font-variant-numeric: tabular-nums;
}
div[data-testid="stMetricDelta"] { font-family: 'JetBrains Mono', monospace !important; font-size: 0.75rem !important; }

/* tabs */
button[data-baseweb="tab"] { background: transparent !important; color: var(--text-muted) !important; font-weight: 500 !important; font-size: 0.8125rem !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--text) !important; border-bottom: 2px solid var(--accent) !important; }

/* sidebar */
section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }

/* header strip */
.strip {
    display: flex; gap: 28px; align-items: center;
    padding: 10px 0 14px 0; border-bottom: 1px solid var(--border);
    margin-bottom: 24px;
    font-size: 0.8125rem; color: var(--text-muted);
    font-family: 'JetBrains Mono', monospace;
}
.strip .dot { display:inline-block; width:6px; height:6px; border-radius:50%; margin-right:6px; }
.dot-green { background: var(--green); }
.dot-amber { background: var(--amber); }
.dot-red { background: var(--red); }

/* section header with caption */
.section-cap { color: var(--text-muted); font-size: 0.75rem; margin-top: -6px; margin-bottom: 8px; }

/* big primary card */
.primary-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    padding: 22px 24px; position: relative;
}
.primary-label { font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--text-muted); font-weight: 600; }
.primary-value { font-family: 'JetBrains Mono', monospace; font-size: 2.4rem; font-weight: 600; color: var(--text); margin-top: 6px; font-variant-numeric: tabular-nums; }
.primary-delta { font-family: 'JetBrains Mono', monospace; font-size: 0.8125rem; margin-top: 6px; }
.delta-pos { color: var(--green); }
.delta-neg { color: var(--red); }
.delta-sub { color: var(--text-muted); margin-left: 8px; }

/* sparkline helper */
.spark { width: 100%; height: 46px; }

/* table tweaks */
.stDataFrame thead tr th { background: var(--surface) !important; color: var(--text-muted) !important; font-weight: 600 !important; font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.04em; border-bottom: 1px solid var(--border) !important; }
.stDataFrame tbody tr td { border-bottom: 1px solid var(--border) !important; font-family: 'JetBrains Mono', monospace; font-size: 0.8125rem !important; }
.stDataFrame { border: 1px solid var(--border); border-radius: 10px; }

/* progress-like bar for quality */
.qbar { background: var(--surface-2); height: 6px; border-radius: 3px; overflow: hidden; margin-top: 6px; }
.qbar > div { background: var(--accent); height: 100%; }

/* plotly transparent */
.js-plotly-plot .plotly .modebar { display:none !important; }

/* note bar */
.note { background: var(--surface); border-left: 3px solid var(--accent); padding: 10px 14px; border-radius: 6px; font-size: 0.8125rem; color: #C7D0E4; }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# DATA
# ==========================================================
@st.cache_data
def load_and_clean(path="data/sales.csv"):
    df = pd.read_csv(path)
    raw = len(df)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "revenue"])
    df["units"] = pd.to_numeric(df["units"], errors="coerce").fillna(0)
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    df = df.drop_duplicates()
    report = {
        "raw_rows": raw,
        "clean_rows": len(df),
        "removed_rows": raw - len(df),
        "removed_pct": round((raw - len(df)) / raw * 100, 2) if raw else 0,
    }
    return df, report

df, report = load_and_clean()

# Synthetic monthly targets (so the dashboard can show "vs target")
df["month"] = df["date"].dt.to_period("M").astype(str)
monthly = df.groupby("month")["revenue"].sum().reset_index()
monthly["target"] = monthly["revenue"].apply(lambda x: int(x * 1.1))

# ==========================================================
# SIDEBAR (collapsed by default; power-users open it)
# ==========================================================
with st.sidebar:
    st.markdown("### Filters")
    min_d, max_d = df["date"].min(), df["date"].max()
    date_range = st.date_input("Period", [min_d, max_d])
    regions = st.multiselect("Region", sorted(df["region"].unique()), default=list(df["region"].unique()))
    cats_pool = sorted(df[df["region"].isin(regions)]["category"].unique()) if regions else []
    cats = st.multiselect("Category", cats_pool, default=cats_pool)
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
    (df["category"].isin(cats))
)
d = df[mask].copy()

# ==========================================================
# HEADER STRIP
# ==========================================================
st.markdown(f"""
<div style="display:flex;justify-content:space-between;align-items:flex-end;">
  <div>
    <div style="font-size:0.72rem;letter-spacing:0.08em;text-transform:uppercase;color:#8A93A6;font-weight:600;">Sales</div>
    <h1 style="margin:2px 0 0 0;">Revenue &amp; Mix</h1>
  </div>
</div>
<div class="strip">
  <span><span class="dot dot-green"></span>{len(d):,} orders</span>
  <span><span class="dot dot-amber"></span>{d['region'].nunique()} regions</span>
  <span><span class="dot dot-red"></span>{d['category'].nunique()} categories</span>
  <span>{date_range[0]} → {date_range[1]}</span>
</div>
""", unsafe_allow_html=True)

# ==========================================================
# PRIMARY + SECONDARY KPIs
# ==========================================================
total_rev = d["revenue"].sum()
total_units = d["units"].sum()
total_orders = len(d)
aov = total_rev / total_orders if total_orders else 0

# period-over-period
mid = len(d) // 2
if mid > 0:
    p1, p2 = d.iloc[:mid]["revenue"].sum(), d.iloc[mid:]["revenue"].sum()
    delta = ((p2 - p1) / p1 * 100) if p1 else 0
else:
    delta = 0

# primary card
col_p, col_s1, col_s2, col_s3 = st.columns([1.6, 1, 1, 1])
with col_p:
    sign = "+" if delta >= 0 else ""
    cls = "delta-pos" if delta >= 0 else "delta-neg"
    st.markdown(f"""
    <div class="primary-card">
      <div class="primary-label">Total revenue</div>
      <div class="primary-value">Rs. {total_rev:,.0f}</div>
      <div class="primary-delta {cls}">{sign}{delta:.1f}% <span class="delta-sub">vs. prior half</span></div>
    </div>
    """, unsafe_allow_html=True)
with col_s1:
    st.metric("Orders", f"{total_orders:,}")
with col_s2:
    st.metric("Units", f"{total_units:,.0f}")
with col_s3:
    st.metric("Avg order", f"Rs. {aov:,.0f}")

# ==========================================================
# ROW 2 — TREND vs TARGET + MIX DONUT
# ==========================================================
c1, c2 = st.columns([2, 1])

with c1:
    st.markdown("### Revenue vs monthly target")
    st.markdown('<div class="section-cap">Targets are set at +10% over prior month.</div>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly["month"], y=monthly["target"], name="Target",
        marker_color="#262C38", hovertemplate="Target<br>%{x}<br>Rs. %{y:,.0f}<extra></extra>"
    ))
    fig.add_trace(go.Bar(
        x=monthly["month"], y=monthly["revenue"], name="Actual",
        marker_color="#4C7DFF", hovertemplate="Actual<br>%{x}<br>Rs. %{y:,.0f}<extra></extra>"
    ))
    fig.update_layout(
        barmode="group",
        template="plotly_dark",
        paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
        font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
        height=320, margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)),
        xaxis=dict(showgrid=False, showline=True, linecolor="#262C38"),
        yaxis=dict(showgrid=True, gridcolor="#1B2029", zeroline=False, tickformat=",.0f"),
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.markdown("### Category mix")
    cat_mix = d.groupby("category")["revenue"].sum().reset_index()
    fig_d = go.Figure(go.Pie(
        labels=cat_mix["category"], values=cat_mix["revenue"], hole=0.62,
        marker=dict(colors=["#4C7DFF", "#2ECC8F", "#F4B740", "#B18CFF", "#FF7A8A"]),
        textinfo="none",
        hovertemplate="%{label}<br>Rs. %{value:,.0f}<extra></extra>"
    ))
    fig_d.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
        font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
        height=320, margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False
    )
    st.plotly_chart(fig_d, use_container_width=True)
    # manual legend
    legend_html = "".join([
        f"<div style='display:flex;justify-content:space-between;font-size:0.75rem;font-family:JetBrains Mono;color:#C7D0E4;margin-top:4px;'>"
        f"<span><span style='display:inline-block;width:8px;height:8px;border-radius:2px;background:{c};margin-right:6px;'></span>{cat}</span>"
        f"<span>Rs. {val:,.0f}</span></div>"
        for cat, val, c in zip(cat_mix["category"], cat_mix["revenue"], ["#4C7DFF","#2ECC8F","#F4B740","#B18CFF","#FF7A8A"])
    ])
    st.markdown(legend_html, unsafe_allow_html=True)

# ==========================================================
# ROW 3 — DAILY TREND + REGION BARS
# ==========================================================
c3, c4 = st.columns([2, 1])

with c3:
    st.markdown("### Daily revenue")
    daily = d.groupby("date", as_index=False)["revenue"].sum().sort_values("date")
    fig_l = go.Figure()
    fig_l.add_trace(go.Scatter(
        x=daily["date"], y=daily["revenue"], mode="lines",
        line=dict(color="#4C7DFF", width=2.2),
        fill="tozeroy", fillcolor="rgba(76,125,255,0.08)",
        hovertemplate="%{x|%b %d}<br>Rs. %{y:,.0f}<extra></extra>"
    ))
    fig_l.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
        font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
        height=260, margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
        xaxis=dict(showgrid=False, showline=True, linecolor="#262C38"),
        yaxis=dict(showgrid=True, gridcolor="#1B2029", zeroline=False, tickformat=",.0f"),
        hovermode="x unified"
    )
    st.plotly_chart(fig_l, use_container_width=True)

with c4:
    st.markdown("### Regional share")
    reg = d.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=True)
    fig_r = go.Figure(go.Bar(
        y=reg["region"], x=reg["revenue"], orientation="h",
        marker_color="#4C7DFF",
        hovertemplate="%{y}<br>Rs. %{x:,.0f}<extra></extra>"
    ))
    fig_r.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117", plot_bgcolor="#0E1117",
        font=dict(family="JetBrains Mono", size=11, color="#8A93A6"),
        height=260, margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
        xaxis=dict(showgrid=True, gridcolor="#1B2029", zeroline=False, tickformat=",.0f"),
        yaxis=dict(showgrid=False)
    )
    st.plotly_chart(fig_r, use_container_width=True)

# ==========================================================
# ROW 4 — TABS: PRODUCTS / EXCEPTIONS / RAW
# ==========================================================
st.markdown("---")
t1, t2, t3 = st.tabs(["Product detail", "Exceptions", "Raw data"])

with t1:
    prod = d.groupby("product", as_index=False).agg(
        revenue=("revenue", "sum"),
        units=("units", "sum"),
        orders=("date", "count")
    ).sort_values("revenue", ascending=False)
    prod["revenue"] = prod["revenue"].map(lambda x: f"Rs. {x:,.0f}")
    prod["units"] = prod["units"].map(lambda x: f"{x:,.0f}")
    st.dataframe(prod, use_container_width=True, hide_index=True, height=300)

with t2:
    if len(d) > 2 and d["revenue"].std() > 0:
        d["z"] = (d["revenue"] - d["revenue"].mean()) / d["revenue"].std()
        ex = d[d["z"].abs() > 1.5].sort_values("z", ascending=False).copy()
        if not ex.empty:
            ex["date"] = ex["date"].dt.strftime("%b %d, %Y")
            ex["revenue"] = ex["revenue"].map(lambda x: f"Rs. {x:,.0f}")
            ex["z"] = ex["z"].map(lambda x: f"{x:.2f}")
            st.markdown(f"**{len(ex)}** rows outside Z ±1.5")
            st.dataframe(ex[["date","region","category","product","units","revenue","z"]],
                         use_container_width=True, hide_index=True, height=300)
        else:
            st.success("No outliers in current filter.")
    else:
        st.info("Not enough data to compute outliers.")

with t3:
    st.dataframe(d, use_container_width=True, height=300)
    st.download_button("Download CSV", d.to_csv(index=False).encode("utf-8"),
                       "sales_filtered.csv", "text/csv")

st.markdown("---")
st.caption("Python · Pandas · Plotly · Streamlit")
