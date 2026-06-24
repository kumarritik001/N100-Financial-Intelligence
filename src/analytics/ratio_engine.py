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

    cf = pd.read_sql(
        "SELECT * FROM cashflow",
        conn
    )

    return pnl, bs, cf

def build_base_dataframe(
        pnl,
        bs,
        cf
):

    df = pnl.merge(
        bs,
        on=["company_id", "year"],
        how="left"
    )

    df = df.merge(
        cf,
        on=["company_id", "year"],
        how="left"
    )

    return df

def add_profitability(df):

    df["npm"] = (
        df["net_profit"]
        /
        df["sales"].replace(0, pd.NA)
    ) * 100

    df["opm"] = (
        df["operating_profit"]
        /
        df["sales"].replace(0, pd.NA)
    ) * 100

    equity = (
        df["equity_capital"]
        +
        df["reserves"]
    )

    df["roe"] = (
        df["net_profit"]
        /
        equity.replace(0, pd.NA)
    ) * 100

    return df

def add_leverage(df):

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

    df["debt_ratio"] = (
        df["borrowings"]
        /
        df["total_assets"]
        .replace(0, pd.NA)
    )

    df["interest_coverage"] = (
        df["operating_profit"]
        /
        df["interest"]
        .replace(0, pd.NA)
    )

    return df

def add_growth(df):

    df = df.sort_values(
        ["company_id", "year"]
    )

    df["sales_growth"] = (
        df.groupby("company_id")["sales"]
        .pct_change()
        * 100
    )

    df["profit_growth"] = (
        df.groupby("company_id")["net_profit"]
        .pct_change()
        * 100
    )

    return df

def add_cashflow(df):

    df["ocf"] = (
        df["operating_activity"]
    )

    capital_base = (
        df["fixed_assets"]
        +
        df["cwip"]
    )

    df["capex"] = (
        capital_base.groupby(
            df["company_id"]
        ).diff()
    )

    df["fcf"] = (
        df["ocf"]
        -
        df["capex"]
    )

    df["cash_conversion_ratio"] = (
        df["ocf"]
        /
        df["net_profit"]
        .replace(0, pd.NA)
    )

    return df

def add_efficiency(df):

    df["asset_turnover"] = (
        df["sales"]
        /
        df["total_assets"]
        .replace(0, pd.NA)
    )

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

def build_financial_ratios(df):

    return df[
        [
            "company_id",
            "year",

            "npm",
            "opm",
            "roe",

            "de_ratio",
            "debt_ratio",
            "interest_coverage",

            "sales_growth",
            "profit_growth",

            "ocf",
            "fcf",
            "cash_conversion_ratio",

            "asset_turnover",
            "capital_efficiency",
            "asset_productivity"
        ]
    ]

def save_to_db(
        ratios_df,
        conn
):

    ratios_df.to_sql(
        "financial_ratios",
        conn,
        if_exists="replace",
        index=False
    )

    print(
        "financial_ratios table created"
    )

if __name__ == "__main__":

    conn = get_connection()

    pnl, bs, cf = load_data(conn)

    df = build_base_dataframe(
        pnl,
        bs,
        cf
    )

    df = add_profitability(df)

    df = add_leverage(df)

    df = add_growth(df)

    df = add_cashflow(df)

    df = add_efficiency(df)

    ratios_df = build_financial_ratios(df)

    save_to_db(
        ratios_df,
        conn
    )

    print(
        ratios_df.head()
    )

    conn.close()

