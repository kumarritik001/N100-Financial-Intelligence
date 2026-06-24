import streamlit as st
import pandas as pd
import sqlite3

# ==========================
# CONFIG
# ==========================

st.set_page_config(
    page_title="Company Analysis",
    layout="wide"
)

st.title("🏢 Company Analysis")

# ==========================
# DATABASE
# ==========================

@st.cache_resource
def get_connection():
    return sqlite3.connect(
        "database/nifty100.db",
        check_same_thread=False
    )

conn = get_connection()

# ==========================
# LOAD COMPANY LIST
# ==========================

try:
    companies = pd.read_sql(
        """
        SELECT DISTINCT company_id
        FROM financial_ratios
        ORDER BY company_id
        """,
        conn
    )

except Exception as e:
    st.error(f"Error loading companies: {e}")
    st.stop()

company_list = companies["company_id"].tolist()

# ==========================
# DROPDOWN
# ==========================

selected_company = st.selectbox(
    "Select Company",
    company_list
)

# ==========================
# LOAD COMPANY DATA
# ==========================

try:

    ratios = pd.read_sql(
        f"""
        SELECT *
        FROM financial_ratios
        WHERE company_id='{selected_company}'
        """,
        conn
    )

    health = pd.read_sql(
        f"""
        SELECT *
        FROM health_scores
        WHERE company_id='{selected_company}'
        """,
        conn
    )

    rankings = pd.read_sql(
        f"""
        SELECT *
        FROM company_rankings
        WHERE company_id='{selected_company}'
        """,
        conn
    )

    alerts = pd.read_sql(
        f"""
        SELECT *
        FROM alerts
        WHERE company_id='{selected_company}'
        """,
        conn
    )

    flags = pd.read_sql(
        f"""
        SELECT *
        FROM red_flags
        WHERE company_id='{selected_company}'
        """,
        conn
    )

except Exception as e:
    st.error(f"Database Error: {e}")
    st.stop()

# ==========================
# LATEST RECORDS
# ==========================

if not ratios.empty:
    latest_ratio = ratios.iloc[-1]
else:
    latest_ratio = None

if not health.empty:
    latest_health = health.iloc[-1]
else:
    latest_health = None

if not rankings.empty:
    latest_rank = rankings.iloc[-1]
else:
    latest_rank = None

# ==========================
# KPI CARDS
# ==========================

st.subheader("📈 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Health Score",
        round(float(latest_health["health_score"]), 2)
        if latest_health is not None and "health_score" in latest_health
        else "N/A"
    )

with col2:
    st.metric(
        "Company Rank",
        int(latest_rank["company_rank"])
        if latest_rank is not None and "company_rank" in latest_rank
        else "N/A"
    )

with col3:
    st.metric(
        "ROE",
        round(float(latest_ratio["roe"]), 2)
        if latest_ratio is not None and "roe" in latest_ratio
        else "N/A"
    )

with col4:
    st.metric(
        "Sales Growth",
        round(float(latest_ratio["sales_growth"]), 2)
        if latest_ratio is not None and "sales_growth" in latest_ratio
        else "N/A"
    )

# ==========================
# RATIOS TABLE
# ==========================

st.subheader("📊 Financial Ratios")

if not ratios.empty:
    st.dataframe(
        ratios.tail(10),
        use_container_width=True
    )
else:
    st.warning("No ratio data found")

# ==========================
# RED FLAGS
# ==========================

st.subheader("🚨 Red Flags")

if not flags.empty:
    st.dataframe(
        flags,
        use_container_width=True
    )
else:
    st.success("No Red Flags Found")

# ==========================
# ALERTS
# ==========================

st.subheader("🔔 Alerts")

if not alerts.empty:
    st.dataframe(
        alerts,
        use_container_width=True
    )
else:
    st.info("No Alerts Found")

# ==========================
# DEBUG SECTION
# ==========================

with st.expander("Debug Info"):
    st.write("Selected Company:", selected_company)
    st.write("Ratios Rows:", len(ratios))
    st.write("Health Rows:", len(health))
    st.write("Ranking Rows:", len(rankings))
    st.write("Alerts Rows:", len(alerts))
    st.write("Flags Rows:", len(flags))