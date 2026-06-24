import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

import src.analytics.ratio_engine as ratio_engine


def get_connection():

    return sqlite3.connect(
        "database/nifty100.db"
    )


def load_data(conn):

    ratios = pd.read_sql(
        "SELECT * FROM financial_ratios",
        conn
    )

    required_ratio_columns = {
        "company_id",
        "year",
        "roe",
        "de_ratio",
        "sales_growth",
        "profit_growth"
    }

    if not required_ratio_columns.issubset(set(ratios.columns)):
        print("Rebuilding financial_ratios table with analytics engine...")
        pnl, bs, cf = ratio_engine.load_data(conn)
        df = ratio_engine.build_base_dataframe(pnl, bs, cf)
        df = ratio_engine.add_profitability(df)
        df = ratio_engine.add_leverage(df)
        df = ratio_engine.add_growth(df)
        df = ratio_engine.add_cashflow(df)
        df = ratio_engine.add_efficiency(df)
        ratios = ratio_engine.build_financial_ratios(df)
        ratio_engine.save_to_db(ratios, conn)

    health = pd.read_sql(
        "SELECT * FROM health_scores",
        conn
    )

    sectors = pd.read_sql(
        "SELECT * FROM sectors",
        conn
    )

    return ratios, health, sectors

def merge_data(
        ratios,
        health,
        sectors
):

    df = ratios.merge(

        health[
            [
                "company_id",
                "year",
                "health_score"
            ]
        ],

        on=[
            "company_id",
            "year"
        ],

        how="left"
    )

    df = df.merge(

        sectors[
            [
                "company_id",
                "broad_sector"
            ]
        ].rename(
            columns={"broad_sector": "sector"}
        ),

        on="company_id",

        how="left"
    )

    return df

def latest_year_data(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    valid_years = df.dropna(subset=["year_dt"])

    if valid_years.empty:
        return df

    year_counts = valid_years["year_dt"].value_counts()
    most_common_count = year_counts.iloc[0]
    candidate_years = year_counts[year_counts == most_common_count].index
    latest_year = max(candidate_years)

    return df[
        df["year_dt"] == latest_year
    ]

def calculate_sector_metrics(df):

    sector_metrics = (

        df.groupby("sector")

        .agg({

            "company_id": "count",

            "roe": "mean",

            "sales_growth": "mean",

            "profit_growth": "mean",

            "de_ratio": "mean",

            "health_score": "mean"

        })

        .reset_index()

    )

    sector_metrics.columns = [

        "sector",

        "company_count",

        "avg_roe",

        "avg_sales_growth",

        "avg_profit_growth",

        "avg_de_ratio",

        "avg_health_score"

    ]

    return sector_metrics

def rank_sectors(df):

    df["sector_rank"] = (

        df["avg_health_score"]

        .rank(
            ascending=False,
            method="dense"
        )

        .astype(int)

    )

    return df.sort_values(
        "sector_rank"
    )

def save_results(
        sector_metrics,
        conn
):

    sector_metrics.to_sql(

        "sector_metrics",

        conn,

        if_exists="replace",

        index=False

    )

    print(
        "sector_metrics table created"
    )

def save_csv(df):

    df.to_csv(

        "logs/sector_metrics.csv",

        index=False

    )

    print(
        "sector_metrics.csv generated"
    )
    
if __name__ == "__main__":

    conn = get_connection()

    ratios, health, sectors = load_data(conn)

    df = merge_data(ratios, health, sectors)

    df = latest_year_data(df)

    sector_metrics = calculate_sector_metrics(df)

    sector_metrics = rank_sectors(sector_metrics)

    save_results(sector_metrics, conn)

    save_csv(sector_metrics)

    print(sector_metrics)

    conn.close()