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
# LOAD DATA
# =========================

def load_data(conn):

    ratios = pd.read_sql(
        """
        SELECT
            r.*,
            h.health_score,
            h.health_band
        FROM financial_ratios r
        LEFT JOIN health_scores h
        ON r.company_id = h.company_id
        AND r.year = h.year
        """,
        conn
    )

    return ratios


# =========================
# SCREENER FUNCTION
# =========================

def run_screener(
    df,
    min_roe=None,
    max_de=None,
    min_sales_growth=None,
    min_profit_growth=None,
    min_health_score=None
):

    result = df.copy()

    if min_roe is not None:
        result = result[
            result["roe"] >= min_roe
        ]

    if max_de is not None:
        result = result[
            result["de_ratio"] <= max_de
        ]

    if min_sales_growth is not None:
        result = result[
            result["sales_growth"]
            >= min_sales_growth
        ]

    if min_profit_growth is not None:
        result = result[
            result["profit_growth"]
            >= min_profit_growth
        ]

    if min_health_score is not None:
        result = result[
            result["health_score"]
            >= min_health_score
        ]

    return result


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(conn)

    screened = run_screener(
        df,
        min_roe=15,
        max_de=0.5,
        min_sales_growth=10,
        min_health_score=70
    )

    print("\nScreening Results:\n")

    print(
        screened[
            [
                "company_id",
                "year",
                "roe",
                "de_ratio",
                "sales_growth",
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