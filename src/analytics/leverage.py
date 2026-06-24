import sqlite3
import pandas as pd


def get_connection():
    return sqlite3.connect(
        "database/nifty100.db"
    )

def load_data(conn):

    pnl = pd.read_sql(
        "SELECT * FROM profitandloss",
        conn
    )

    bs = pd.read_sql(
        "SELECT * FROM balancesheet",
        conn
    )

    return pnl, bs

def merge_data(pnl, bs):

    return pnl.merge(
        bs,
        on=["company_id", "year"],
        how="left"
    )

def calculate_de_ratio(df):

    equity = (
        df["equity_capital"]
        +
        df["reserves"]
    )

    df["de_ratio"] = (
        df["borrowings"]
        /
        equity.replace(0, pd.NA)
    )

    return df

def calculate_debt_ratio(df):

    df["debt_ratio"] = (
        df["borrowings"]
        /
        df["total_assets"].replace(
            0,
            pd.NA
        )
    )

    return df

def calculate_interest_coverage(df):

    df["interest_coverage"] = (
        df["operating_profit"]
        /
        df["interest"].replace(
            0,
            pd.NA
        )
    )

    return df

def calculate_leverage_metrics(df):

    df = calculate_de_ratio(df)

    df = calculate_debt_ratio(df)

    df = calculate_interest_coverage(df)

    return df

if __name__ == "__main__":

    conn = get_connection()

    pnl, bs = load_data(conn)

    merged = merge_data(
        pnl,
        bs
    )

    result = calculate_leverage_metrics(
        merged
    )

    print(
        result[
            [
                "company_id",
                "year",
                "de_ratio",
                "debt_ratio",
                "interest_coverage"
            ]
        ].head()
    )

    conn.close()