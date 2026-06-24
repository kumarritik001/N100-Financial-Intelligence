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

    return pd.read_sql(
        """
        SELECT
            company_id,
            year,
            sales_growth,
            profit_growth
        FROM financial_ratios
        """,
        conn
    )


# =====================================
# CLASSIFY ACCELERATION
# =====================================

def classify_acceleration(
        oldest,
        middle,
        latest
):

    if pd.isna(oldest) or pd.isna(middle) or pd.isna(latest):
        return "Unknown"

    if oldest < middle < latest:
        return "Accelerating"

    elif oldest > middle > latest:
        return "Decelerating"

    else:
        return "Mixed"
    

# =====================================
# BUILD ACCELERATION TABLE
# =====================================

def create_acceleration(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    df = df.sort_values(
        ["company_id", "year_dt"]
    )

    results = []

    for company in df["company_id"].unique():

        company_df = df[
            df["company_id"] == company
        ].sort_values("year_dt")

        if len(company_df) < 3:
            continue

        latest_3 = company_df.tail(3)

        sales_values = (
            latest_3["sales_growth"]
            .tolist()
        )

        profit_values = (
            latest_3["profit_growth"]
            .tolist()
        )

        results.append({

            "company_id":
                company,

            "sales_acceleration":
                classify_acceleration(
                    sales_values[0],
                    sales_values[1],
                    sales_values[2]
                ),

            "profit_acceleration":
                classify_acceleration(
                    profit_values[0],
                    profit_values[1],
                    profit_values[2]
                )

        })

    return pd.DataFrame(results)


# =====================================
# SAVE RESULTS
# =====================================

def save_results(
        acceleration,
        conn
):

    acceleration.to_sql(

        "growth_acceleration",

        conn,

        if_exists="replace",

        index=False

    )

    print(
        "growth_acceleration table created"
    )


# =====================================
# SAVE CSV
# =====================================

def save_csv(acceleration):

    acceleration.to_csv(
        "logs/growth_acceleration.csv",
        index=False
    )

    print(
        "growth_acceleration.csv generated"
    )


# =====================================
# MAIN
# =====================================

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(
        conn
    )

    acceleration = create_acceleration(
        df
    )

    save_results(
        acceleration,
        conn
    )

    save_csv(
        acceleration
    )

    print(
        "\nGROWTH ACCELERATION SAMPLE\n"
    )

    print(
        acceleration.head(20)
    )

    conn.close()