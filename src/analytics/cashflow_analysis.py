import sqlite3
import pandas as pd


def get_connection():

    return sqlite3.connect(
        "database/nifty100.db"
    )


def load_data(conn):

    cashflow = pd.read_sql(
        "SELECT * FROM cashflow",
        conn
    )

    pnl = pd.read_sql(
        "SELECT * FROM profitandloss",
        conn
    )

    bs = pd.read_sql(
        "SELECT * FROM balancesheet",
        conn
    )

    return cashflow, pnl, bs

def prepare_data(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    return df.sort_values(
        ["company_id", "year_dt"]
    )

def merge_data(
        cashflow,
        pnl,
        bs
):

    df = cashflow.merge(
        pnl[
            [
                "company_id",
                "year",
                "net_profit"
            ]
        ],
        on=[
            "company_id",
            "year"
        ],
        how="left"
    )

    df = df.merge(
        bs[
            [
                "company_id",
                "year",
                "fixed_assets",
                "cwip"
            ]
        ],
        on=[
            "company_id",
            "year"
        ],
        how="left"
    )

    return df

def calculate_ocf(df):

    df["ocf"] = df[
        "operating_activity"
    ]

    return df

def calculate_capex(df):

    df["capital_base"] = (
        df["fixed_assets"]
        +
        df["cwip"]
    )

    df["capex"] = (
        df.groupby("company_id")
        ["capital_base"]
        .diff()
    )

    return df

def calculate_fcf(df):

    df["fcf"] = (
        df["ocf"]
        -
        df["capex"]
    )

    return df

def calculate_ccr(df):

    df["cash_conversion_ratio"] = (
        df["ocf"]
        /
        df["net_profit"]
        .replace(0, pd.NA)
    )

    return df

def calculate_cashflow_metrics(df):

    df = calculate_ocf(df)

    df = calculate_capex(df)

    df = calculate_fcf(df)

    df = calculate_ccr(df)

    return df

if __name__ == "__main__":

    conn = get_connection()

    cashflow, pnl, bs = load_data(
        conn
    )

    cashflow = prepare_data(
        cashflow
    )

    pnl = prepare_data(
        pnl
    )

    bs = prepare_data(
        bs
    )

    df = merge_data(
        cashflow,
        pnl,
        bs
    )

    result = calculate_cashflow_metrics(
        df
    )

    print(
        result[
            [
                "company_id",
                "year",
                "ocf",
                "fcf",
                "cash_conversion_ratio"
            ]
        ].head(15)
    )

    conn.close()