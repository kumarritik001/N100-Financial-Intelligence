import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(
    page_title="Peer Comparison",
    layout="wide"
)

st.title("⚔️ Peer Comparison Dashboard")

# =====================================
# DB CONNECTION
# =====================================

conn = sqlite3.connect(
    "database/nifty100.db",
    check_same_thread=False
)

# =====================================
# LOAD TABLES
# =====================================

companies = pd.read_sql(
    "SELECT * FROM sectors",
    conn
)

ratios = pd.read_sql(
    "SELECT * FROM financial_ratios",
    conn
)

health = pd.read_sql(
    "SELECT * FROM health_scores",
    conn
)

rankings = pd.read_sql(
    "SELECT * FROM company_rankings",
    conn
)

# =====================================
# COMPANY SELECTION
# =====================================

company_list = sorted(
    companies["company_id"].dropna().unique()
)

selected_company = st.selectbox(
    "Select Company",
    company_list
)

# =====================================
# COMPANY INFO
# =====================================

company_info = companies[
    companies["company_id"] == selected_company
]

broad_sector = company_info[
    "broad_sector"
].iloc[0]

sub_sector = company_info[
    "sub_sector"
].iloc[0]

st.success(
    f"Broad Sector: {broad_sector}"
)

st.info(
    f"Sub Sector: {sub_sector}"
)

# =====================================
# PEER COMPANIES
# =====================================

peer_companies = companies[
    companies["broad_sector"] == broad_sector
]["company_id"].unique()

st.subheader(
    f"Peer Companies ({len(peer_companies)})"
)

st.write(
    ", ".join(peer_companies)
)

# =====================================
# LATEST HEALTH DATA
# =====================================

if not health.empty:

    health["year_dt"] = pd.to_datetime(
        health["year"],
        errors="coerce"
    )

    health = (
        health
        .sort_values(
            ["company_id", "year_dt"]
        )
        .groupby("company_id")
        .tail(1)
    )

    health = health[
        health["company_id"]
        .isin(peer_companies)
    ]

# =====================================
# LATEST RATIOS
# =====================================

if not ratios.empty:

    ratios["year_dt"] = pd.to_datetime(
        ratios["year"],
        errors="coerce"
    )

    ratios = (
        ratios
        .sort_values(
            ["company_id", "year_dt"]
        )
        .groupby("company_id")
        .tail(1)
    )

    ratios = ratios[
        ratios["company_id"]
        .isin(peer_companies)
    ]

# =====================================
# HEALTH SCORE
# =====================================

if (
    not health.empty
    and "health_score" in health.columns
):

    st.subheader(
        "Health Score Comparison"
    )

    fig = px.bar(
        health,
        x="company_id",
        y="health_score"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================
# ROE
# =====================================

if (
    not ratios.empty
    and "roe" in ratios.columns
):

    st.subheader(
        "ROE Comparison"
    )

    fig = px.bar(
        ratios,
        x="company_id",
        y="roe"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================
# SALES GROWTH
# =====================================

if (
    not ratios.empty
    and "sales_growth" in ratios.columns
):

    st.subheader(
        "Sales Growth Comparison"
    )

    fig = px.bar(
        ratios,
        x="company_id",
        y="sales_growth"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================
# PEER RANKINGS
# =====================================

if not rankings.empty:

    peer_rankings = rankings[
        rankings["company_id"]
        .isin(peer_companies)
    ]

    st.subheader(
        "Peer Rankings"
    )

    st.dataframe(
        peer_rankings,
        use_container_width=True
    )

# =====================================
# DEBUG
# =====================================

with st.expander("Debug Info"):

    st.write(
        "Selected Company:",
        selected_company
    )

    st.write(
        "Broad Sector:",
        broad_sector
    )

    st.write(
        "Sub Sector:",
        sub_sector
    )

    st.write(
        "Peer Count:",
        len(peer_companies)
    )

    st.write(
        companies.columns.tolist()
    )

conn.close()