import streamlit as st
import pandas as pd
import sqlite3
from io import BytesIO

st.set_page_config(
    page_title="Export Reports",
    layout="wide"
)

st.title("📊 Company Report Export")

# =====================================
# DATABASE
# =====================================

conn = sqlite3.connect(
    "database/nifty100.db",
    check_same_thread=False
)

# =====================================
# LOAD COMPANIES
# =====================================

companies = pd.read_sql(
    """
    SELECT DISTINCT company_id
    FROM financial_ratios
    ORDER BY company_id
    """,
    conn
)

company = st.selectbox(
    "Select Company",
    companies["company_id"]
)

# =====================================
# FETCH DATA
# =====================================

ratios = pd.read_sql(
    f"""
    SELECT *
    FROM financial_ratios
    WHERE company_id='{company}'
    """,
    conn
)

health = pd.read_sql(
    f"""
    SELECT *
    FROM health_scores
    WHERE company_id='{company}'
    """,
    conn
)

rankings = pd.read_sql(
    f"""
    SELECT *
    FROM company_rankings
    WHERE company_id='{company}'
    """,
    conn
)

alerts = pd.read_sql(
    f"""
    SELECT *
    FROM alerts
    WHERE company_id='{company}'
    """,
    conn
)

flags = pd.read_sql(
    f"""
    SELECT *
    FROM red_flags
    WHERE company_id='{company}'
    """,
    conn
)

conn.close()

# =====================================
# PREVIEW
# =====================================

st.subheader("Report Preview")

st.write("Financial Ratios")
st.dataframe(ratios.head())

# =====================================
# EXPORT FUNCTION
# =====================================

def create_excel():

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        ratios.to_excel(
            writer,
            sheet_name="Financial Ratios",
            index=False
        )

        health.to_excel(
            writer,
            sheet_name="Health Score",
            index=False
        )

        rankings.to_excel(
            writer,
            sheet_name="Rankings",
            index=False
        )

        alerts.to_excel(
            writer,
            sheet_name="Alerts",
            index=False
        )

        flags.to_excel(
            writer,
            sheet_name="Red Flags",
            index=False
        )

    output.seek(0)

    return output

# =====================================
# DOWNLOAD
# =====================================

excel_file = create_excel()

st.download_button(
    label="📥 Download Excel Report",
    data=excel_file,
    file_name=f"{company}_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)