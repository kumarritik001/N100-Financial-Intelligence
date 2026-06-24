import sqlite3


def create_database():

    conn = sqlite3.connect(
        "database/nifty100.db"
    )

    print("Database Created Successfully")

    conn.close()


if __name__ == "__main__":
    create_database()


import sqlite3


def create_connection():
    return sqlite3.connect("database/nifty100.db")


def create_tables(conn):

    conn.executescript("""

   CREATE TABLE IF NOT EXISTS financial_ratios (

    company_id TEXT,
    year TEXT,

    npm REAL,
    opm REAL,
    roe REAL,

    de_ratio REAL,
    debt_ratio REAL,
    interest_coverage REAL,

    sales_growth REAL,
    profit_growth REAL,

    sales_cagr_3y REAL,
    profit_cagr_3y REAL,

    ocf REAL,
    fcf REAL,
    cash_conversion_ratio REAL,

    asset_turnover REAL,
    capital_efficiency REAL,
    asset_productivity REAL
);
    """)

    conn.commit()


def main():

    conn = create_connection()

    create_tables(conn)

    conn.close()

    print("Database and Tables Created Successfully")


if __name__ == "__main__":
    main()

