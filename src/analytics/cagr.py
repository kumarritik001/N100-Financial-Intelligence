import sqlite3
import pandas as pd


def get_connection():
    return sqlite3.connect(
        "database/nifty100.db"
    )


def load_data(conn):

    return pd.read_sql(
        "SELECT * FROM profitandloss",
        conn
    )

def prepare_data(df):

    df["year_dt"] = pd.to_datetime(
        df["year"],
        format="%b %Y",
        errors="coerce"
    )

    df = df.sort_values(
        ["company_id", "year_dt"]
    )

    return df

def calculate_cagr(
        beginning,
        ending,
        years
):

    if (
        beginning <= 0
        or ending <= 0
        or years <= 0
    ):
        return None

    return (
        (
            ending / beginning
        ) ** (1 / years)
        - 1
    ) * 100

def company_cagr(group):

    group = group.sort_values(
        "year_dt"
    )

    result = {}

    company = group.iloc[0]["company_id"]

    result["company_id"] = company

    if len(group) >= 4:

        sales_start = group.iloc[-4]["sales"]
        sales_end = group.iloc[-1]["sales"]

        profit_start = group.iloc[-4]["net_profit"]
        profit_end = group.iloc[-1]["net_profit"]

        result["sales_cagr_3y"] = calculate_cagr(
            sales_start,
            sales_end,
            3
        )

        result["profit_cagr_3y"] = calculate_cagr(
            profit_start,
            profit_end,
            3
        )

    else:

        result["sales_cagr_3y"] = None
        result["profit_cagr_3y"] = None

    return result

def generate_cagr(df):

    records = []

    for _, group in df.groupby(
        "company_id"
    ):

        records.append(
            company_cagr(group)
        )

    return pd.DataFrame(records)

if __name__ == "__main__":

    conn = get_connection()

    df = load_data(conn)

    df = prepare_data(df)

    cagr_df = generate_cagr(df)

    print(
        cagr_df.head()
    )

    conn.close()

cagr_df.to_csv(
    "data/processed/cagr_metrics.csv",
    index=False
)

print(cagr_df.sort_values(
    "sales_cagr_3y",
    ascending=False
).head(10))