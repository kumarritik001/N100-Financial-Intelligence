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
            roe,
            sales_growth,
            profit_growth,
            de_ratio,
            interest_coverage
        FROM financial_ratios
        """,
        conn
    )

    # Remove duplicate health scores
    health = pd.read_sql(
        """
        SELECT
            company_id,
            year,
            AVG(health_score) AS health_score
        FROM health_scores
        GROUP BY company_id, year
        """,
        conn
    )

    df = ratios.merge(
        health,
        on=["company_id", "year"],
        how="left"
    )

    return df


# =====================================
# LATEST RECORD PER COMPANY
# =====================================

def latest_year_data(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    latest_df = (

        df.sort_values(
            ["company_id", "year_dt"]
        )

        .groupby("company_id")

        .tail(1)

        .copy()

    )

    return latest_df


# =====================================
# NORMALIZATION
# =====================================

def normalize(series):

    series = pd.to_numeric(
        series,
        errors="coerce"
    )

    min_val = series.min()
    max_val = series.max()

    if pd.isna(min_val) or pd.isna(max_val):
        return pd.Series(
            [50] * len(series),
            index=series.index
        )

    if max_val == min_val:
        return pd.Series(
            [50] * len(series),
            index=series.index
        )

    return (
        (
            series - min_val
        )
        /
        (
            max_val - min_val
        )
        * 100
    ).round(2)


# =====================================
# CREATE RADAR DATA
# =====================================

def create_radar_data(df):

    # Convert columns to numeric
    numeric_cols = [
        "roe",
        "sales_growth",
        "profit_growth",
        "de_ratio",
        "interest_coverage",
        "health_score"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    print("\nROE Stats")
    print(df["roe"].describe())

    print("\nSales Growth Stats")
    print(df["sales_growth"].describe())

    radar = pd.DataFrame()

    radar["company_id"] = df["company_id"]

    # Positive metrics
    radar["roe_score"] = normalize(df["roe"])

    radar["sales_growth_score"] = normalize(
        df["sales_growth"]
    )

    radar["profit_growth_score"] = normalize(
        df["profit_growth"]
    )

    radar["health_score_norm"] = normalize(
        df["health_score"]
    )

    # Lower debt is better
    radar["debt_score"] = (
        100 - normalize(df["de_ratio"])
    ).round(2)

    # Higher coverage is better
    radar["coverage_score"] = normalize(
        df["interest_coverage"]
    )

    return radar

# =====================================
# SAVE RESULTS
# =====================================

def save_results(radar, conn):

    radar.to_sql(
        "radar_metrics",
        conn,
        if_exists="replace",
        index=False
    )

    print(
        "radar_metrics table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(radar):

    radar.to_csv(
        "logs/radar_metrics.csv",
        index=False
    )

    print(
        "radar_metrics.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(conn)

    df = latest_year_data(df)

    radar = create_radar_data(df)

    save_results(
        radar,
        conn
    )

    save_csv(
        radar
    )

    print("\nShape:", radar.shape)

    print("\nSample Data:\n")

    print(
        radar.head(20)
    )

    conn.close()