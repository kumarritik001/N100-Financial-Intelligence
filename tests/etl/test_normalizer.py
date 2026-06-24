import pandas as pd
#test excel loader
"""
def load_excel(file_path):

    #Load Excel file.
    #Many project files have headers on row 2.
    
    df = pd.read_excel(file_path, header=1)
    return df

if __name__ == "__main__":
    df = load_excel("data/raw/analysis.xlsx")
    print(df.head())
    print(df.columns)
"""

#tests normalizer

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from src.etl.normalizer import normalize_ticker, normalize_year

def test_ticker():
    assert normalize_ticker(" tcs ") == "TCS"

def test_year():
    assert normalize_year("Mar-23") == "2023-03"