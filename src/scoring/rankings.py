import sqlite3
import pandas as pd


# =========================
# DATABASE CONNECTION
# =========================

def get_connection():

    return sqlite3.connect(
        "database/nifty100.db"
    )


# =========================
# LOAD HEALTH SCORES
# =========================

def load_health_scores(conn):

    return pd.read_sql(
        """
        SELECT *
        FROM health_scores
        """,
        conn
    )


# =========================
# CREATE RANKINGS
# =========================

def create_rankings(df):

    latest_year = df["year"].max()

    latest_df = df[
        df["year"] == latest_year
    ].copy()

    latest_df["company_rank"] = (

        latest_df["health_score"]

        .rank(
            ascending=False,
            method="dense"
        )

        .astype(int)

    )

    latest_df = latest_df.sort_values(
        "company_rank"
    )

    return latest_df


# =========================
# SAVE TO DATABASE
# =========================

def save_rankings(df, conn):

    df.to_sql(
        "company_rankings",
        conn,
        if_exists="replace",
        index=False
    )

    print(
        "company_rankings table created"
    )


# =========================
# SAVE CSV
# =========================

def save_csv(df):

    df.to_csv(
        "logs/company_rankings.csv",
        index=False
    )

    print(
        "company_rankings.csv generated"
    )


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    conn = get_connection()

    health_scores = load_health_scores(
        conn
    )

    rankings = create_rankings(
        health_scores
    )

    save_rankings(
        rankings,
        conn
    )

    save_csv(
        rankings
    )

    print("\nTOP 20 COMPANIES\n")

    print(

        rankings[
            [
                "company_rank",
                "company_id",
                "health_score",
                "health_band"
            ]
        ]
        .sort_values(
            "health_score",
            ascending=False
        )
        .head(20)

    )

    conn.close()