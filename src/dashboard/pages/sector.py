import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(
    page_title="Sector Intelligence",
    layout="wide"
)

st.title("🏭 Sector Intelligence Dashboard")

# =====================================
# DB CONNECTION
# =====================================

conn = sqlite3.connect(
    "database/nifty100.db",
    check_same_thread=False
)

# =====================================
# LOAD DATA
# =====================================

sector_df = pd.read_sql(
    """
    SELECT *
    FROM sector_metrics
    """,
    conn
)

conn.close()

# =====================================
# CHECK DATA
# =====================================

if sector_df.empty:

    st.error(
        "sector_metrics table is empty."
    )

    st.stop()

# =====================================
# OVERVIEW
# =====================================

st.subheader("Sector Overview")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total Sectors",
        sector_df["sector"].nunique()
    )

with col2:

    if "avg_roe" in sector_df.columns:

        st.metric(
            "Average ROE",
            round(
                sector_df["avg_roe"].mean(),
                2
            )
        )

with col3:

    if "avg_health_score" in sector_df.columns:

        st.metric(
            "Average Health Score",
            round(
                sector_df[
                    "avg_health_score"
                ].mean(),
                2
            )
        )

# =====================================
# TABLE
# =====================================

st.subheader("Sector Metrics")

st.dataframe(
    sector_df,
    use_container_width=True
)

# =====================================
# ROE CHART
# =====================================

if "avg_roe" in sector_df.columns:

    fig = px.bar(
        sector_df,
        x="sector",
        y="avg_roe",
        title="Average ROE by Sector"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================
# HEALTH SCORE CHART
# =====================================

if "avg_health_score" in sector_df.columns:

    fig = px.bar(
        sector_df,
        x="sector",
        y="avg_health_score",
        title="Average Health Score by Sector"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =====================================
# DEBUG
# =====================================

with st.expander("Debug"):

    st.write(
        "Rows:",
        len(sector_df)
    )

    st.write(
        "Columns:",
        sector_df.columns.tolist()
    )