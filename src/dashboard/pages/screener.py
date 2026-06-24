import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Investment Screener",
    layout="wide"
)

st.title("🔍 Investment Screener")

# =====================================
# DATABASE
# =====================================

conn = sqlite3.connect(
    "database/nifty100.db",
    check_same_thread=False
)

# =====================================
# LOAD RATIOS
# =====================================

df = pd.read_sql(
    """
    SELECT *
    FROM financial_ratios
    """,
    conn
)

# =====================================
# DEBUG
# =====================================

st.sidebar.write(
    "Total Rows:",
    len(df)
)

st.sidebar.write(
    "Companies:",
    df["company_id"].nunique()
)

# =====================================
# LATEST RECORD PER COMPANY
# =====================================

df["year_dt"] = pd.to_datetime(
    df["year"],
    errors="coerce"
)

df = (
    df
    .sort_values(
        ["company_id", "year_dt"]
    )
    .groupby(
        "company_id",
        as_index=False
    )
    .last()
)

# =====================================
# NUMERIC CONVERSION
# =====================================

numeric_cols = [
    "roe",
    "sales_growth",
    "profit_growth",
    "de_ratio"
]

for col in numeric_cols:

    if col in df.columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

# =====================================
# FILTERS
# =====================================

st.sidebar.header("Filters")

roe_filter = st.sidebar.slider(
    "Minimum ROE",
    0,
    50,
    10
)

sales_filter = st.sidebar.slider(
    "Minimum Sales Growth",
    -50,
    100,
    0
)

profit_filter = st.sidebar.slider(
    "Minimum Profit Growth",
    -50,
    100,
    0
)

debt_filter = st.sidebar.slider(
    "Maximum Debt Ratio",
    0.0,
    5.0,
    2.0
)

# =====================================
# APPLY FILTERS
# =====================================

filtered = df.copy()

if "roe" in filtered.columns:
    filtered = filtered[
        filtered["roe"] >= roe_filter
    ]

if "sales_growth" in filtered.columns:
    filtered = filtered[
        filtered["sales_growth"] >= sales_filter
    ]

if "profit_growth" in filtered.columns:
    filtered = filtered[
        filtered["profit_growth"] >= profit_filter
    ]

if "de_ratio" in filtered.columns:
    filtered = filtered[
        filtered["de_ratio"] <= debt_filter
    ]

# =====================================
# RESULTS
# =====================================

st.subheader(
    f"Results ({len(filtered)} Companies)"
)

show_cols = [
    c for c in [
        "company_id",
        "roe",
        "sales_growth",
        "profit_growth",
        "de_ratio",
        "interest_coverage"
    ]
    if c in filtered.columns
]

st.dataframe(
    filtered[show_cols],
    use_container_width=True
)

# =====================================
# DOWNLOAD
# =====================================

csv = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "📥 Download Results",
    csv,
    "screener_results.csv",
    "text/csv"
)