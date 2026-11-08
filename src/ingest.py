import argparse
from pathlib import Path

import pandas as pd
import pyarrow

from logger import logger


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", help="in file path", required=True, type=Path, dest="in")
    parser.add_argument("--dest", help="destination path", required=True, type=Path, dest="dest")
    args = parser.parse_args()
    return vars(args)


def ingest_watchlist(in_path: Path, dest_path: Path):
    df = pd.read_csv(
        in_path,
        dtype={
            "Watched?": "boolean",
            "Year": "Int64",
        },
        na_values=[""],
        keep_default_na=True,
    )

    df = df.rename(
        columns={
            "Watched?": "watched",
            "Title": "title",
            "Year": "year",
            "Genre": "genres",
            "Suggested by": "suggested_by",
        }
    )

    for col in ["title", "genres", "suggested_by"]:
        df[col] = df[col].str.strip()

    invalid_mask = df["title"].isna() | df["title"].str.strip().eq("") | df["year"].isna()
    invalid_indices = df.index[invalid_mask]
    if len(invalid_indices) > 0:
        logger.warning("The following columns are invalid:")
        logger.warning(df.iloc[invalid_indices])

    df = df.drop(invalid_indices)

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(dest_path, index=False)


if __name__ == "__main__":
    args = parse_args()
    in_path = args["in"]
    dest_path = args["dest"]
    ingest_watchlist(in_path, dest_path)
