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
        "SELECT * FROM financial_ratios",
        conn
    )

    health = pd.read_sql(
        "SELECT company_id, year, health_score FROM health_scores",
        conn
    )

    df = ratios.merge(
        health,
        on=["company_id", "year"],
        how="left"
    )

    return df


# =====================================
# TREND CLASSIFIER
# =====================================

def classify_trend(current, previous):

    if pd.isna(current) or pd.isna(previous):
        return "Unknown"

    if current > previous:
        return "Improving"

    elif current < previous:
        return "Declining"

    else:
        return "Stable"


# =====================================
# BUILD TREND TABLE
# =====================================

def create_trends(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    df = df.sort_values(
        ["company_id", "year_dt"]
    )

    trend_records = []

    metrics = [
        "roe",
        "sales_growth",
        "profit_growth",
        "health_score"
    ]

    for company in df["company_id"].unique():

        company_df = df[
            df["company_id"] == company
        ].sort_values("year_dt")

        if len(company_df) < 2:
            continue

        latest = company_df.iloc[-1]
        previous = company_df.iloc[-2]

        for metric in metrics:

            trend_records.append({

                "company_id":
                    company,

                "metric":
                    metric,

                "latest_value":
                    latest[metric],

                "previous_value":
                    previous[metric],

                "trend":
                    classify_trend(
                        latest[metric],
                        previous[metric]
                    )
            })

    return pd.DataFrame(
        trend_records
    )


# =====================================
# SAVE RESULTS
# =====================================

def save_results(
        trends,
        conn
):

    trends.to_sql(

        "company_trends",

        conn,

        if_exists="replace",

        index=False

    )

    print(
        "company_trends table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(trends):

    trends.to_csv(
        "logs/company_trends.csv",
        index=False
    )

    print(
        "company_trends.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(
        conn
    )

    trends = create_trends(
        df
    )

    save_results(
        trends,
        conn
    )

    save_csv(
        trends
    )

    print("\nTREND SAMPLE\n")

    print(
        trends.head(20)
    )

    conn.close()