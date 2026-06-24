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
# LOAD TABLES
# =====================================

def load_data(conn):

    trends = pd.read_sql(
        "SELECT * FROM company_trends",
        conn
    )

    growth = pd.read_sql(
        "SELECT * FROM growth_acceleration",
        conn
    )

    flags = pd.read_sql(
        "SELECT * FROM red_flags",
        conn
    )

    rankings = pd.read_sql(
        "SELECT * FROM company_rankings",
        conn
    )

    leaders = pd.read_sql(
        "SELECT * FROM sector_leaders",
        conn
    )

    return (
        trends,
        growth,
        flags,
        rankings,
        leaders
    )


# =====================================
# GENERATE ALERTS
# =====================================

def generate_alerts(
        trends,
        growth,
        flags,
        rankings,
        leaders
):

    alerts = []

    # Trend Alerts
    for _, row in trends.iterrows():

        if row["trend"] == "Improving":

            alerts.append([

                row["company_id"],

                f"{row['metric']} improving"

            ])

        elif row["trend"] == "Declining":

            alerts.append([

                row["company_id"],

                f"{row['metric']} declining"

            ])

    # Growth Alerts
    for _, row in growth.iterrows():

        if row["sales_acceleration"] == "Accelerating":

            alerts.append([

                row["company_id"],

                "Sales growth accelerating"

            ])

        if row["profit_acceleration"] == "Accelerating":

            alerts.append([

                row["company_id"],

                "Profit growth accelerating"

            ])

    # Risk Alerts
    for _, row in flags.iterrows():

        alerts.append([

            row["company_id"],

            row["flag"]

        ])

    # Top 10 Companies
    if "company_rank" in rankings.columns:

        top10 = rankings[
            rankings["company_rank"] <= 10
        ]

        for _, row in top10.iterrows():

            alerts.append([

                row["company_id"],

                "Top 10 ranked company"

            ])

    # Sector Leaders
    for _, row in leaders.iterrows():

        alerts.append([

            row["company_id"],

            f"Sector leader - {row['sector']}"

        ])

    return pd.DataFrame(

        alerts,

        columns=[
            "company_id",
            "alert"
        ]

    )


# =====================================
# SAVE RESULTS
# =====================================

def save_results(alerts, conn):

    alerts.to_sql(

        "alerts",

        conn,

        if_exists="replace",

        index=False

    )

    print(
        "alerts table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(alerts):

    alerts.to_csv(

        "logs/alerts.csv",

        index=False

    )

    print(
        "alerts.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    (
        trends,
        growth,
        flags,
        rankings,
        leaders
    ) = load_data(conn)

    alerts = generate_alerts(

        trends,
        growth,
        flags,
        rankings,
        leaders

    )

    save_results(
        alerts,
        conn
    )

    save_csv(
        alerts
    )

    print("\nTOTAL ALERTS:", len(alerts))

    print("\nSAMPLE ALERTS\n")

    print(
        alerts.head(20)
    )

    conn.close()