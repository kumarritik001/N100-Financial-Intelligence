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

def merge_data(
        pnl,
        bs
):

    return pnl.merge(
        bs,
        on=["company_id", "year"],
        how="left"
    )

def calculate_asset_turnover(df):

    df["asset_turnover"] = (
        df["sales"]
        /
        df["total_assets"]
        .replace(0, pd.NA)
    )

    return df

def calculate_capital_efficiency(df):

    capital = (
        df["equity_capital"]
        +
        df["reserves"]
        +
        df["borrowings"]
    )

    df["capital_efficiency"] = (
        df["sales"]
        /
        capital.replace(
            0,
            pd.NA
        )
    )

    return df

def calculate_asset_productivity(df):

    df["asset_productivity"] = (
        df["net_profit"]
        /
        df["total_assets"]
        .replace(
            0,
            pd.NA
        )
    )

    return df

def calculate_efficiency_metrics(df):

    df = calculate_asset_turnover(df)

    df = calculate_capital_efficiency(df)

    df = calculate_asset_productivity(df)

    return df

if __name__ == "__main__":

    conn = get_connection()

    pnl, bs = load_data(conn)

    df = merge_data(
        pnl,
        bs
    )

    result = calculate_efficiency_metrics(
        df
    )

    print(
        result[
            [
                "company_id",
                "year",
                "asset_turnover",
                "capital_efficiency",
                "asset_productivity"
            ]
        ].head()
    )

    conn.close()