import sqlite3
import pandas as pd


def get_connection():

    conn = sqlite3.connect(
        "database/nifty100.db"
    )

    return conn

def load_table(
        file_path,
        table_name,
        conn,
        header=1
):

    df = pd.read_excel(
        file_path,
        header=header
    )

    df.to_sql(
        table_name,
        conn,
        if_exists="replace",
        index=False
    )

    print(
        f"{table_name} loaded successfully"
    )

def load_companies(conn):

    load_table(
        "data/raw/companies.xlsx",
        "companies",
        conn
    )

def load_profitandloss(conn):

    load_table(
        "data/raw/profitandloss.xlsx",
        "profitandloss",
        conn
    )


def load_balancesheet(conn):

    load_table(
        "data/raw/balancesheet.xlsx",
        "balancesheet",
        conn
    )


def load_cashflow(conn):

    load_table(
        "data/raw/cashflow.xlsx",
        "cashflow",
        conn
    )


def load_analysis(conn):

    load_table(
        "data/raw/analysis.xlsx",
        "analysis",
        conn
    )


def load_documents(conn):

    load_table(
        "data/raw/documents.xlsx",
        "documents",
        conn
    )


def load_prosandcons(conn):

    load_table(
        "data/raw/prosandcons.xlsx",
        "prosandcons",
        conn
    )

def load_sectors(conn):

    load_table(
        "data/supporting/sectors.xlsx",
        "sectors",
        conn,
        header=0
    )

def load_stock_price(conn):

    load_table(
        "data/supporting/stock_prices.xlsx",
        "stock_price",
        conn,
        header=0
    )

def load_financial_ratios(conn):

    load_table(
        "data/supporting/financial_ratios.xlsx",
        "financial_ratios",
        conn,
        header=0
    )

def load_market_cap(conn):

    load_table(
        "data/supporting/market_cap.xlsx",
        "market_cap",
        conn,
        header=0
    )

def load_peer_groups(conn):

    load_table(
        "data/supporting/peer_groups.xlsx",
        "peer_groups",
        conn,
        header=0
    )


def main():

    conn = get_connection()

    load_companies(conn)

    load_profitandloss(conn)

    load_balancesheet(conn)

    load_cashflow(conn)

    load_analysis(conn)

    load_documents(conn)

    load_prosandcons(conn)

    load_sectors(conn)

    load_stock_price(conn)

    load_financial_ratios(conn)

    load_market_cap(conn)

    load_peer_groups(conn)

    conn.close()

    print(
        "\nAll files loaded successfully"
    )

if __name__ == "__main__":
    main()