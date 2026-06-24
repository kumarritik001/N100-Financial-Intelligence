import pandas as pd

def load_excel(file_path):
    """
    Load Excel file.
    Many project files have headers on row 2.
    """
    df = pd.read_excel(file_path, header=1)
    return df

if __name__ == "__main__":
    df = load_excel("data/raw/analysis.xlsx")
    print(df.head())
    print(df.columns)