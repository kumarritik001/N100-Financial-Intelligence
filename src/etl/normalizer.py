def normalize_ticker(ticker):
    """
    Convert ticker to standard format.
    Example:
    ' tcs ' -> 'TCS'
    'infy' -> 'INFY'
    """

    if ticker is None:
        return None

    return str(ticker).strip().upper()

''' check --
print(normalize_ticker(" tcs "))
print(normalize_ticker("infy"))
'''

def normalize_year(year):
    """
    Convert:
    Mar-23 -> 2023-03
    Mar-24 -> 2024-03
    """

    if year is None:
        return None

    year = str(year).strip()

    month_map = {
        "Mar": "03",
        "Dec": "12"
    }

    if "-" not in year:
        return year

    month, yy = year.split("-")

    full_year = f"20{yy}"

    return f"{full_year}-{month_map.get(month, '03')}"


''' check -
print(normalize_year("Mar-23"))
print(normalize_year("Dec-22"))
'''

