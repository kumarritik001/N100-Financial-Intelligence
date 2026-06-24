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
# LOAD CASHFLOW DATA
# =====================================

def load_data(conn):

    return pd.read_sql(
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


# =====================================
# CLASSIFICATION LOGIC
# =====================================

def classify_capital_allocation(row):

    ocf = row["operating_activity"]
    invest = row["investing_activity"]
    finance = row["financing_activity"]

    if pd.isna(ocf):
        return "Unknown"

    # Cash Burner
    if ocf < 0:
        return "Cash Burner"

    # Efficient Allocator
    if (
        ocf > 0
        and invest < 0
        and finance <= 0
    ):
        return "Efficient Allocator"

    # Debt Driven
    if finance > 0:
        return "Debt Driven Growth"

    # Default
    return "Stable Operator"


# =====================================
# APPLY CLASSIFICATION
# =====================================

def build_matrix(df):

    df["capital_allocation_type"] = (

        df.apply(
            classify_capital_allocation,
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
            "operating_activity",
            "investing_activity",
            "financing_activity",
            "capital_allocation_type"
        ]
    ]

    result.to_sql(
        "capital_allocation",
        conn,
        if_exists="replace",
        index=False
    )

    print(
        "capital_allocation table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(df):

    df.to_csv(
        "logs/capital_allocation.csv",
        index=False
    )

    print(
        "capital_allocation.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(
        conn
    )

    df = build_matrix(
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
                "capital_allocation_type"
            ]
        ].head(20)
    )

    conn.close()