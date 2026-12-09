import argparse
import datetime as dt
import sys
from pathlib import Path
from typing import Any

import pandas as pd

from movie_analytics import logger
from movie_analytics.constants import DATA_FOLDER

DATA_STORAGE: Path = DATA_FOLDER
PROCESSED_DATA_STORAGE = DATA_STORAGE / "processed"
RAW_DATA_STORAGE = DATA_STORAGE / "raw"
DEFAULT_DESTINATION_FILE = PROCESSED_DATA_STORAGE / f"{dt.datetime.now():%Y-%m-%d_%H-%M-%S}.parquet"


def parse_args() -> dict[str, Any]:
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", help="in file path", required=True, type=Path, dest="in")
    parser.add_argument(
        "--dest",
        help="destination path",
        required=False,
        type=Path,
        default=DEFAULT_DESTINATION_FILE,
        dest="dest",
    )
    return vars(parser.parse_args())


class IngestCommand:
    def __init__(self, in_path: Path, dest_path: Path):
        self.in_path = in_path
        self.dest_path = dest_path

    def ingest_watchlist(self):
        logger.info("Importing watchlist...")
        if not self.in_path.exists():
            logger.error(f"Could not find file at {self.in_path}. Exiting...")
            sys.exit(1)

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

        self.archive_input_and_output(df)

    def archive_input_and_output(self, df: pd.DataFrame) -> None:
        raw_backup_output = RAW_DATA_STORAGE / f"{dt.datetime.now().strftime('%d-%m-%y_%H:%M:%S')}.csv"
        raw_backup_output.parent.mkdir(parents=True, exist_ok=True)
        self.dest_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(self.dest_path, index=False)
        logger.info(f"Wrote {len(df)} movies to '{self.dest_path}'")

        self.in_path.copy(raw_backup_output)
        logger.info(f"Saved input to {raw_backup_output}")


if __name__ == "__main__":
    args = parse_args()
    in_path = args["in"]
    dest_path = args["dest"]
    ingest = IngestCommand(in_path, dest_path)
    ingest.ingest_watchlist()
