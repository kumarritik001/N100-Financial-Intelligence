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

    return pnl

def prepare_data(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    df = df.sort_values(
        ["company_id", "year_dt"]
    )

    return df

def calculate_sales_growth(df):

    df["sales_growth"] = (
        df.groupby("company_id")["sales"]
        .pct_change()
        * 100
    )

    return df

def calculate_profit_growth(df):

    df["profit_growth"] = (
        df.groupby("company_id")["net_profit"]
        .pct_change()
        * 100
    )

    return df

def calculate_growth_metrics(df):

    df = calculate_sales_growth(df)

    df = calculate_profit_growth(df)

    return df

if __name__ == "__main__":

    conn = get_connection()

    pnl = load_data(conn)

    pnl = prepare_data(pnl)

    result = calculate_growth_metrics(
        pnl
    )

    print(
        result[
            [
                "company_id",
                "year",
                "sales",
                "sales_growth",
                "net_profit",
                "profit_growth"
            ]
        ].head(15)
    )

    conn.close()

