from pathlib import Path

import pandas as pd


def read_csv_file(
    path: Path,
    columns: list[str]
) -> pd.DataFrame:

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    df = pd.read_csv(path, header=None)

    if df.shape[1] != len(columns):
        raise ValueError(
            f"Expected {len(columns)} columns, "
            f"got {df.shape[1]}"
        )

    df.columns = columns

    if df.isna().any().any():
        raise ValueError("Missing values found")

    return df