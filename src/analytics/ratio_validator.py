import sqlite3
import pandas as pd


def get_connection():

    return sqlite3.connect(
        "database/nifty100.db"
    )


def load_ratios(conn):

    return pd.read_sql(
        "SELECT * FROM financial_ratios",
        conn
    )

def validate_ratios(df):

    issues = []

    for _, row in df.iterrows():

        if pd.notna(row["roe"]):

            if row["roe"] < -100 or row["roe"] > 100:

                issues.append(
                    [
                        row["company_id"],
                        row["year"],
                        "ROE_OUT_OF_RANGE"
                    ]
                )

        if pd.notna(row["de_ratio"]):

            if row["de_ratio"] < 0:

                issues.append(
                    [
                        row["company_id"],
                        row["year"],
                        "NEGATIVE_DE_RATIO"
                    ]
                )

        if pd.notna(row["cash_conversion_ratio"]):

            if row["cash_conversion_ratio"] < 0:

                issues.append(
                    [
                        row["company_id"],
                        row["year"],
                        "NEGATIVE_CASH_CONVERSION"
                    ]
                )

    return pd.DataFrame(
        issues,
        columns=[
            "company_id",
            "year",
            "issue"
        ]
    )

def save_report(report):

    report.to_csv(
        "logs/ratio_validation.csv",
        index=False
    )

    print(
        "ratio_validation.csv generated"
    )

def create_summary(df):

    summary = pd.DataFrame({

        "metric":[
            "roe",
            "de_ratio",
            "npm",
            "opm",
            "asset_turnover"
        ],

        "mean":[
            df["roe"].mean(),
            df["de_ratio"].mean(),
            df["npm"].mean(),
            df["opm"].mean(),
            df["asset_turnover"].mean()
        ]
    })

    summary.to_csv(
        "logs/ratio_summary.csv",
        index=False
    )

    print(
        "ratio_summary.csv generated"
    )

if __name__ == "__main__":

    conn = get_connection()

    ratios = load_ratios(conn)

    report = validate_ratios(
        ratios
    )

    save_report(
        report
    )

    create_summary(
        ratios
    )

    print(
        f"Validation Issues: {len(report)}"
    )

    conn.close()

