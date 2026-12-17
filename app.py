import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Business Intelligence Dashboard", layout="wide")

@st.cache_data
def load_and_clean(path="data/sales.csv"):
    df = pd.read_csv(path)
    raw_rows = len(df)

    # Automated cleaning pipeline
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

df, report = load_and_clean()

st.title("Business Intelligence Dashboard")
st.caption("Automated data cleaning + real-time business metrics")

# Sidebar filters
st.sidebar.header("Filters")
min_date, max_date = df["date"].min(), df["date"].max()
date_range = st.sidebar.date_input("Date range", [min_date, max_date])
regions = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=list(df["region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=list(df["category"].unique()))

mask = (
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1])) &
    (df["region"].isin(regions)) &
    (df["category"].isin(categories))
)
filtered = df[mask]

# KPI cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"Rs. {filtered['revenue'].sum():,.0f}")
col2.metric("Orders", f"{len(filtered)}")
col3.metric("Units Sold", f"{filtered['units'].sum():,.0f}")
aov = filtered["revenue"].sum() / len(filtered) if len(filtered) else 0
col4.metric("Avg Order Value", f"Rs. {aov:,.0f}")

# Revenue over time
st.subheader("Revenue Over Time")
daily = filtered.groupby("date", as_index=False)["revenue"].sum()
fig_line = px.line(daily, x="date", y="revenue", markers=True, title="Daily Revenue")
st.plotly_chart(fig_line, use_container_width=True)

# Category & region breakdown
c1, c2 = st.columns(2)
with c1:
    cat = filtered.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    st.plotly_chart(px.bar(cat, x="category", y="revenue", title="Revenue by Category"), use_container_width=True)
with c2:
    reg = filtered.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    st.plotly_chart(px.bar(reg, x="region", y="revenue", title="Revenue by Region"), use_container_width=True)

# Data quality panel
st.subheader("Data Quality Report")
st.json(report)

# Export
st.download_button(
    "Download Filtered Data (CSV)",
    filtered.to_csv(index=False).encode("utf-8"),
    "filtered_sales.csv",
    "text/csv",
)

st.caption("Built with Python, Pandas, Plotly, and Streamlit")
