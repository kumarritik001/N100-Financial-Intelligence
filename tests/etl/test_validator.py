import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
from src.etl.validator import validate_dataframe, validate_required_columns

def test_validator():
    df = pd.DataFrame({
        "company_id":[1,2]
    })

    issues = validate_dataframe(df)
    missing = validate_required_columns(df)

    assert len(issues) == 0
    assert len(missing) == 0