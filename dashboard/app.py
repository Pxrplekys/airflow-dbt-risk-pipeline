import os
import requests
import pandas as pd
import streamlit as st
import plotly.express as px

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "dev-secret-key")

st.set_page_config(page_title="Risk Reporting", layout="wide")
st.title("Bank/Insurance Risk & Portfolio Reporting")

headers = {"x-api-key": API_KEY}

left, right = st.columns(2)

with left:
    st.subheader("Portfolio KPIs (EAD / defaults)")
    limit = st.slider("Months (portfolio)", min_value=6, max_value=36, value=24, step=6)

    r = requests.get(f"{API_BASE}/kpis/portfolio", headers=headers, params={"limit": limit}, timeout=30)
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    df["month"] = pd.to_datetime(df["month"])

    if not df.empty:
        latest = df.iloc[-1]
        c1, c2, c3 = st.columns(3)
        c1.metric("Total EAD (latest)", f"{latest['total_ead']:,.0f}")
        c2.metric("Defaulted EAD share", f"{latest['defaulted_share']*100:.2f}%")
        c3.metric("Active contracts", f"{int(latest['active_contracts']):,}")

    fig = px.line(df, x="month", y=["total_ead", "defaulted_ead"], markers=True)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Default Rates by Segment")
    months = st.slider("Months (default rates)", min_value=6, max_value=24, value=12, step=6)

    r = requests.get(f"{API_BASE}/kpis/default-rates", headers=headers, params={"limit_months": months}, timeout=30)
    r.raise_for_status()
    df2 = pd.DataFrame(r.json())
    df2["month"] = pd.to_datetime(df2["month"])

    fig2 = px.line(df2, x="month", y="default_rate", color="segment", markers=True)
    st.plotly_chart(fig2, use_container_width=True)

st.divider()
st.caption("Self-service risk reporting for banking/insurance portfolios (API-first analytics).")
