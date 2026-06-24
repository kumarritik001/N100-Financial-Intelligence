import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Alerts Center",
    layout="wide"
)

st.title("🚨 Alerts Center")

# =====================================
# DATABASE
# =====================================

conn = sqlite3.connect(
    "database/nifty100.db",
    check_same_thread=False
)

# =====================================
# LOAD ALERTS
# =====================================

try:

    alerts = pd.read_sql(
        """
        SELECT *
        FROM alerts
        """,
        conn
    )

except Exception as e:

    st.error(
        f"Error loading alerts table: {e}"
    )

    st.stop()

finally:

    conn.close()

# =====================================
# CHECK DATA
# =====================================

if alerts.empty:

    st.warning(
        "No alerts found."
    )

    st.stop()

# =====================================
# OVERVIEW
# =====================================

st.subheader("Alert Summary")

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Total Alerts",
        len(alerts)
    )

with col2:

    st.metric(
        "Companies Covered",
        alerts["company_id"].nunique()
    )

# =====================================
# COMPANY FILTER
# =====================================

company_list = sorted(
    alerts["company_id"]
    .dropna()
    .unique()
)

selected_company = st.selectbox(
    "Filter by Company",
    ["All Companies"] + company_list
)

if selected_company != "All Companies":

    alerts = alerts[
        alerts["company_id"]
        == selected_company
    ]

# =====================================
# ALERT SEARCH
# =====================================

search_text = st.text_input(
    "Search Alert"
)

if search_text:

    alerts = alerts[
        alerts["alert"]
        .str.contains(
            search_text,
            case=False,
            na=False
        )
    ]

# =====================================
# ALERT TABLE
# =====================================

st.subheader("Alert Feed")

st.dataframe(
    alerts,
    use_container_width=True
)

# =====================================
# ALERT COUNTS
# =====================================

st.subheader(
    "Alert Distribution"
)

if "alert" in alerts.columns:

    alert_counts = (
        alerts["alert"]
        .value_counts()
        .reset_index()
    )

    alert_counts.columns = [
        "Alert",
        "Count"
    ]

    st.dataframe(
        alert_counts,
        use_container_width=True
    )

# =====================================
# DOWNLOAD
# =====================================

csv = alerts.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "📥 Download Alerts",
    csv,
    "alerts.csv",
    "text/csv"
)

# =====================================
# DEBUG
# =====================================

with st.expander(
    "Debug Info"
):

    st.write(
        "Rows:",
        len(alerts)
    )

    st.write(
        "Columns:"
    )

    st.write(
        alerts.columns.tolist()
    )