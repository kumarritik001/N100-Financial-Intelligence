import sqlite3
import pandas as pd


def get_connection():

    conn = sqlite3.connect(
        "database/nifty100.db"
    )

    return conn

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

    merged = pnl.merge(
        bs,
        on=["company_id", "year"],
        how="left"
    )

    return merged

def calculate_npm(df):

    df["npm"] = (
        df["net_profit"]
        /
        df["sales"]
    ) * 100

    return df

def calculate_opm(df):

    df["opm"] = (
        df["operating_profit"]
        /
        df["sales"]
    ) * 100

    return df

def calculate_roe(df):

    equity = (
        df["equity_capital"]
        +
        df["reserves"]
    )

    df["roe_calculated"] = (
        df["net_profit"]
        /
        equity
    ) * 100

    return df

def calculate_profitability_metrics(df):

    df = calculate_npm(df)

    df = calculate_opm(df)

    df = calculate_roe(df)

    return df

if __name__ == "__main__":

    conn = get_connection()

    pnl, bs = load_data(conn)

    merged = merge_data(
        pnl,
        bs
    )

    result = calculate_profitability_metrics(
        merged
    )

    print(
        result[
            [
                "company_id",
                "year",
                "npm",
                "opm",
                "roe_calculated"
            ]
        ].head()
    )

    conn.close()
    