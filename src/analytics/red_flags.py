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

    ratios = pd.read_sql(
        """
        SELECT
            company_id,
            year,
            de_ratio,
            interest_coverage,
            sales_growth,
            profit_growth
        FROM financial_ratios
        """,
        conn
    )

    health = pd.read_sql(
        """
        SELECT
            company_id,
            year,
            health_score
        FROM health_scores
        """,
        conn
    )

    cashflow = pd.read_sql(
        """
        SELECT
            company_id,
            year,
            cash_conversion_ratio
        FROM cashflow_intelligence
        """,
        conn
    )

    df = ratios.merge(
        health,
        on=["company_id", "year"],
        how="left"
    )

    df = df.merge(
        cashflow,
        on=["company_id", "year"],
        how="left"
    )

    return df


# =====================================
# DETECT FLAGS
# =====================================

def detect_flags(df):

    flags = []

    for _, row in df.iterrows():

        company = row["company_id"]
        year = row["year"]

        if pd.notna(row["de_ratio"]):

            if row["de_ratio"] > 2:

                flags.append([
                    company,
                    year,
                    "High Debt"
                ])

        if pd.notna(row["interest_coverage"]):

            if row["interest_coverage"] < 2:

                flags.append([
                    company,
                    year,
                    "Low Interest Coverage"
                ])

        if pd.notna(row["profit_growth"]):

            if row["profit_growth"] < 0:

                flags.append([
                    company,
                    year,
                    "Negative Profit Growth"
                ])

        if pd.notna(row["sales_growth"]):

            if row["sales_growth"] < 0:

                flags.append([
                    company,
                    year,
                    "Negative Sales Growth"
                ])

        if pd.notna(row["cash_conversion_ratio"]):

            if row["cash_conversion_ratio"] < 0.5:

                flags.append([
                    company,
                    year,
                    "Weak Cash Conversion"
                ])

        if pd.notna(row["health_score"]):

            if row["health_score"] < 35:

                flags.append([
                    company,
                    year,
                    "Poor Health Score"
                ])

    return pd.DataFrame(

        flags,

        columns=[
            "company_id",
            "year",
            "flag"
        ]

    )


# =====================================
# SAVE RESULTS
# =====================================

def save_results(flags, conn):

    flags.to_sql(

        "red_flags",

        conn,

        if_exists="replace",

        index=False

    )

    print(
        "red_flags table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(flags):

    flags.to_csv(

        "logs/red_flags.csv",

        index=False

    )

    print(
        "red_flags.csv generated"
    )


# =====================================
# SUMMARY
# =====================================

def flag_summary(flags):

    summary = (

        flags.groupby("flag")

        .size()

        .reset_index(name="count")

        .sort_values(
            "count",
            ascending=False
        )

    )

    return summary


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(conn)

    flags = detect_flags(df)

    save_results(
        flags,
        conn
    )

    save_csv(flags)

    print("\nFLAG SUMMARY\n")

    print(
        flag_summary(flags)
    )

    conn.close()