import sqlite3
import pandas as pd


# =========================
# DATABASE CONNECTION
# =========================

def get_connection():
    return sqlite3.connect(
        "database/nifty100.db"
    )


def load_ratios(conn):
    return pd.read_sql(
        "SELECT * FROM financial_ratios",
        conn
    )


# =========================
# SCORING FUNCTIONS
# =========================

def score_roe(roe):

    if pd.isna(roe):
        return 0

    if roe >= 20:
        return 10
    elif roe >= 15:
        return 8
    elif roe >= 10:
        return 6
    elif roe >= 5:
        return 4
    else:
        return 2


def score_de_ratio(de):

    if pd.isna(de):
        return 0

    if de <= 0.3:
        return 10
    elif de <= 0.5:
        return 8
    elif de <= 1:
        return 6
    elif de <= 2:
        return 4
    else:
        return 2


def score_growth(growth):

    if pd.isna(growth):
        return 0

    if growth >= 20:
        return 10
    elif growth >= 15:
        return 8
    elif growth >= 10:
        return 6
    elif growth >= 5:
        return 4
    else:
        return 2


def score_cash_conversion(ccr):

    if pd.isna(ccr):
        return 0

    if ccr >= 1:
        return 10
    elif ccr >= 0.8:
        return 8
    elif ccr >= 0.5:
        return 6
    elif ccr >= 0.3:
        return 4
    else:
        return 2


# =========================
# HEALTH BAND
# =========================

def assign_health_band(score):

    if score >= 80:
        return "Excellent"

    elif score >= 65:
        return "Good"

    elif score >= 50:
        return "Average"

    elif score >= 35:
        return "Weak"

    else:
        return "Poor"


# =========================
# HEALTH SCORE CALCULATION
# =========================

def calculate_health_score(df):

    df["roe_score"] = (
        df["roe"]
        .apply(score_roe)
    )

    df["de_score"] = (
        df["de_ratio"]
        .apply(score_de_ratio)
    )

    df["sales_growth_score"] = (
        df["sales_growth"]
        .apply(score_growth)
    )

    df["profit_growth_score"] = (
        df["profit_growth"]
        .apply(score_growth)
    )

    df["cash_score"] = (
        df["cash_conversion_ratio"]
        .apply(score_cash_conversion)
    )

    df["health_score"] = (
        df["roe_score"]
        + df["de_score"]
        + df["sales_growth_score"]
        + df["profit_growth_score"]
        + df["cash_score"]
    ) * 2

    df["health_band"] = (
        df["health_score"]
        .apply(assign_health_band)
    )

    return df


# =========================
# SAVE TO DATABASE
# =========================

def save_health_scores(df, conn):

    result = df[
        [
            "company_id",
            "year",
            "health_score",
            "health_band"
        ]
    ]

    result.to_sql(
        "health_scores",
        conn,
        if_exists="replace",
        index=False
    )

    print("health_scores table created")


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    conn = get_connection()

    ratios = load_ratios(conn)

    ratios = calculate_health_score(
        ratios
    )

    save_health_scores(
        ratios,
        conn
    )

    print("\nTop Records:\n")

    print(
        ratios[
            [
                "company_id",
                "year",
                "health_score",
                "health_band"
            ]
        ].head(10)
    )

    conn.close()