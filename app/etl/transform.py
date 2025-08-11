import pandas as pd
from datetime import datetime


def normalize_dates(df: pd.DataFrame, date_cols: list) -> pd.DataFrame:
    for c in date_cols:
        df[c] = pd.to_datetime(df[c], errors='coerce').dt.tz_localize(None)
    return df


def normalize_strings(df: pd.DataFrame, string_cols: list) -> pd.DataFrame:
    for c in string_cols:
        df[c] = (
            df[c]
            .astype(str)  # Ensures all values in the column are strings
            .str.strip()  # Removes leading and trailing whitespace
            .str.replace(r"\s+", " ", regex=True)  # Replaces multiple spaces with a single space
            .str.lower()  # Converts to lowercase
        )
    return df


def normalize_numbers(df: pd.DataFrame, num_cols: list) -> pd.DataFrame:
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    return df


def transform_data(df, string_cols: list = None, num_cols: list = None, date_cols: list = None) -> pd.DataFrame:
    df_transformed = normalize_strings(df, string_cols)
    df_transformed = normalize_numbers(df_transformed, num_cols)
    df_transformed = normalize_dates(df_transformed, date_cols)

    return df_transformed
