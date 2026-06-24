import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from src.etl.loader import load_excel

def test_loader():

    df = load_excel(
        "data/raw/analysis.xlsx"
    )

    assert len(df) > 0