import pandas as pd

REQUIRED_COLUMNS = [
    "company_id"
]

def validate_dataframe(df):
    issues = []

    if df.empty:
        issues.append("DataFrame is empty")

    duplicate_cols = df.columns[df.columns.duplicated()].tolist()

    if duplicate_cols:
        issues.append(
            f"Duplicate columns found: {duplicate_cols}"
        )

    empty_rows = df[df.isnull().all(axis=1)]

    if len(empty_rows) > 0:
        issues.append(
            f"Found {len(empty_rows)} completely empty rows"
        )

    return issues


def validate_required_columns(df):

    missing = []

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            missing.append(col)

    return missing


def save_validation_log(issues):

    if not issues:
        return

    validation_df = pd.DataFrame({
        "issue": issues
    })

    validation_df.to_csv(
        "logs/validation_failures.csv",
        index=False
    )


if __name__ == "__main__":

    df = pd.read_excel(
        "data/raw/analysis.xlsx",
        header=1
    )

    issues = validate_dataframe(df)

    missing = validate_required_columns(df)

    if missing:
        issues.append(
            f"Missing columns: {missing}"
        )

    if issues:
        print("Validation Issues:")
        for issue in issues:
            print("-", issue)

        save_validation_log(issues)

    else:
        print("Validation Passed")