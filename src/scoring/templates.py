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

    return pd.read_sql(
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


# =========================
# TEMPLATE 1
# QUALITY GROWTH
# =========================

def quality_growth(df):

    return df[
        (df["roe"] >= 15)
        &
        (df["de_ratio"] <= 0.5)
        &
        (df["sales_growth"] >= 10)
        &
        (df["health_score"] >= 70)
    ]


# =========================
# TEMPLATE 2
# DEBT FREE
# =========================

def debt_free(df):

    return df[
        (df["de_ratio"] <= 0.1)
    ]


# =========================
# TEMPLATE 3
# HIGH GROWTH
# =========================

def high_growth(df):

    return df[
        (df["sales_growth"] >= 15)
        &
        (df["profit_growth"] >= 15)
    ]


# =========================
# TEMPLATE 4
# COMPOUNDERS
# =========================

def compounders(df):

    return df[
        (df["roe"] >= 18)
        &
        (df["sales_growth"] >= 12)
        &
        (df["profit_growth"] >= 12)
        &
        (df["health_score"] >= 80)
    ]


# =========================
# TEMPLATE 5
# TURNAROUND
# =========================

def turnaround(df):

    return df[
        (df["profit_growth"] >= 25)
        &
        (df["cash_conversion_ratio"] >= 1)
    ]


# =========================
# TEMPLATE 6
# CASH GENERATORS
# =========================

def cash_generators(df):

    return df[
        (df["fcf"] > 0)
        &
        (df["cash_conversion_ratio"] >= 1)
    ]


# =========================
# TEMPLATE RUNNER
# =========================

def run_template(df, template_name):

    templates = {

        "quality_growth": quality_growth,
        "debt_free": debt_free,
        "high_growth": high_growth,
        "compounders": compounders,
        "turnaround": turnaround,
        "cash_generators": cash_generators

    }

    if template_name not in templates:

        raise ValueError(
            f"Template '{template_name}' not found"
        )

    return templates[template_name](df)


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(conn)

    result = run_template(
        df,
        "quality_growth"
    )

    print("\nQUALITY GROWTH STOCKS\n")

    print(

        result[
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