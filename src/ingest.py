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


class IngestCommand:
    def __init__(self, in_path: Path, dest_path: Path):
        self.in_path = in_path
        self.dest_path = dest_path

    def ingest_watchlist(self):
        logger.info("Importing watchlist...")
        df = pd.read_csv(
            self.in_path,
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
            logger.warning("The following rows are invalid:")
            logger.warning(f"\n{df.iloc[invalid_indices]}")
            df = df.drop(invalid_indices)

        self.dest_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(self.dest_path, index=False)
        logger.info(f"Wrote {len(df)} movies to '{self.dest_path}'")


if __name__ == "__main__":
    args = parse_args()
    in_path = args["in"]
    dest_path = args["dest"]
    ingest = IngestCommand(in_path, dest_path)
    ingest.ingest_watchlist()
