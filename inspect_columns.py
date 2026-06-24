import pandas as pd

files = [
    "companies.xlsx",
    "profitandloss.xlsx",
    "balancesheet.xlsx",
    "cashflow.xlsx",
    "analysis.xlsx",
    "documents.xlsx",
    "prosandcons.xlsx",
    "sectors.xlsx",
    "stock_prices.xlsx",
    "market_cap.xlsx",
    "financial_ratios.xlsx",
    "peer_groups.xlsx"
]

for file in files:

    path = f"data/raw/{file}"

    df = pd.read_excel(
        path,
        header=1
    )

    print("\n" + "=" * 50)
    print(file)
    print("=" * 50)

    print(df.columns.tolist())