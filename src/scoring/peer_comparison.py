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
        "SELECT * FROM health_scores",
        conn
    )

    sectors = pd.read_sql(
        "SELECT * FROM sectors",
        conn
    )

    return ratios, health, sectors


# =====================================
# MERGE TABLES
# =====================================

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
                "health_score",
                "health_band"
            ]
        ],

        on=[
            "company_id",
            "year"
        ],

        how="left"
    )

    sector_cols = []
    if "sector" in sectors.columns:
        sector_cols.append("sector")
    elif "broad_sector" in sectors.columns:
        sectors = sectors.rename(
            columns={"broad_sector": "sector"}
        )
        sector_cols.append("sector")

    if "industry" in sectors.columns:
        sector_cols.append("industry")
    elif "sub_sector" in sectors.columns:
        sectors = sectors.rename(
            columns={"sub_sector": "industry"}
        )
        sector_cols.append("industry")

    df = df.merge(

        sectors[
            ["company_id"] + sector_cols
        ],

        on="company_id",

        how="left"
    )

    return df


# =====================================
# LATEST YEAR FILTER
# =====================================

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

    latest_df = df[
        df["year_dt"] == latest_year
    ].copy()

    return latest_df


# =====================================
# PEER RANKINGS
# =====================================

def create_peer_rankings(df):

    df["peer_rank"] = (

        df.groupby("sector")[
            "health_score"
        ]

        .rank(
            ascending=False,
            method="dense",
            na_option="bottom"
        )

        .astype("Int64")

    )

    return df


# =====================================
# PERCENTILE SCORE
# =====================================

def add_percentile(df):

    df["sector_percentile"] = (

        df.groupby("sector")[
            "health_score"
        ]

        .rank(
            pct=True
        )

        * 100

    ).round(2)

    return df


# =====================================
# SECTOR LEADERS
# =====================================

def identify_leaders(df):

    leaders = df[
        df["peer_rank"] == 1
    ].copy()

    return leaders


# =====================================
# SAVE SQLITE TABLES
# =====================================

def save_results(
        peers,
        leaders,
        conn
):

    peers.to_sql(

        "peer_rankings",

        conn,

        if_exists="replace",

        index=False

    )

    leaders.to_sql(

        "sector_leaders",

        conn,

        if_exists="replace",

        index=False

    )

    print(
        "peer_rankings table created"
    )

    print(
        "sector_leaders table created"
    )


# =====================================
# SAVE CSV REPORTS
# =====================================

def save_csv(
        peers,
        leaders
):

    peers.to_csv(
        "logs/peer_rankings.csv",
        index=False
    )

    leaders.to_csv(
        "logs/sector_leaders.csv",
        index=False
    )

    print(
        "peer_rankings.csv generated"
    )

    print(
        "sector_leaders.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    ratios, health, sectors = load_data(
        conn
    )

    df = merge_data(
        ratios,
        health,
        sectors
    )

    df = latest_year_data(
        df
    )

    peers = create_peer_rankings(
        df
    )

    peers = add_percentile(
        peers
    )

    leaders = identify_leaders(
        peers
    )

    save_results(
        peers,
        leaders,
        conn
    )

    save_csv(
        peers,
        leaders
    )

    print("\nSECTOR LEADERS\n")

    print(

        leaders[
            [
                "sector",
                "company_id",
                "health_score",
                "peer_rank",
                "sector_percentile"
            ]
        ]

        .sort_values(
            "health_score",
            ascending=False
        )

    )

    conn.close()