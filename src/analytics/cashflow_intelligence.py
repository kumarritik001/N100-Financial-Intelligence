import sqlite3
import pandas as pd


# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():

    return sqlite3.connect(
        "database/nifty100.db"
    )


# =====================================
# LOAD DATA
# =====================================

def load_data(conn):

    cashflow = pd.read_sql(
        """
        SELECT
            company_id,
            year,
            operating_activity,
            investing_activity,
            financing_activity,
            net_cash_flow
        FROM cashflow
        """,
        conn
    )

    pnl = pd.read_sql(
        """
        SELECT
            company_id,
            year,
            net_profit
        FROM profitandloss
        """,
        conn
    )

    return cashflow, pnl


# =====================================
# MERGE DATA
# =====================================

def merge_data(cashflow, pnl):

    df = cashflow.merge(
        pnl,
        on=["company_id", "year"],
        how="left"
    )

    return df


# =====================================
# CASH FLOW METRICS
# =====================================

def calculate_metrics(df):

    df["ocf"] = df["operating_activity"]

    df["fcf"] = (
        df["operating_activity"]
        +
        df["investing_activity"]
    )

    df["cash_conversion_ratio"] = (

        df["operating_activity"]

        /

        df["net_profit"]

    )

    return df


# =====================================
# CASH FLOW QUALITY
# =====================================

def classify_quality(row):

    ccr = row["cash_conversion_ratio"]

    if pd.isna(ccr):
        return "Unknown"

    if ccr >= 1.0:
        return "Excellent"

    elif ccr >= 0.8:
        return "Good"

    elif ccr >= 0.5:
        return "Average"

    else:
        return "Weak"


# =====================================
# ADD QUALITY COLUMN
# =====================================

def add_quality(df):

    df["cashflow_quality"] = (

        df.apply(
            classify_quality,
            axis=1
        )

    )

    return df


# =====================================
# SAVE RESULTS
# =====================================

def save_results(df, conn):

    result = df[
        [
            "company_id",
            "year",
            "ocf",
            "fcf",
            "cash_conversion_ratio",
            "cashflow_quality"
        ]
    ]

    result.to_sql(
        "cashflow_intelligence",
        conn,
        if_exists="replace",
        index=False
    )

    print(
        "cashflow_intelligence table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(df):

    df.to_csv(
        "logs/cashflow_intelligence.csv",
        index=False
    )

    print(
        "cashflow_intelligence.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    cashflow, pnl = load_data(
        conn
    )

    df = merge_data(
        cashflow,
        pnl
    )

    df = calculate_metrics(
        df
    )

    df = add_quality(
        df
    )

    save_results(
        df,
        conn
    )

    save_csv(
        df
    )

    print(
        df[
            [
                "company_id",
                "year",
                "ocf",
                "fcf",
                "cash_conversion_ratio",
                "cashflow_quality"
            ]
        ].head(20)
    )

    conn.close()