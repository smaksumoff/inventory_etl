import pandas as pd


def load_data(file_path: str, file_type: str = "csv") -> pd.DataFrame:
    if file_type == "csv":
        return pd.read_csv(file_path)
    elif file_type == "json":
        return pd.read_json(file_path)
    raise ValueError("Unsupported file format!")
