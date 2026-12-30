import argparse
import datetime as dt
import sys
from pathlib import Path
from typing import Any

import pandas as pd

from movie_analytics import logger
from movie_analytics.constants import PROCESSED_DATA_STORAGE, RAW_DATA_STORAGE
from movie_analytics.database.postgres import PostgresRepository

DEFAULT_DESTINATION_FILE = PROCESSED_DATA_STORAGE / f"{dt.datetime.now():%Y%m%d_%H%M%S}.parquet"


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


def ingest_raw_watchlist(in_path: Path):
    logger.info("Importing watchlist...")
    if not in_path.exists():
        logger.error(f"Could not find file at {in_path}. Exiting...")
        sys.exit(1)

    df = pd.read_csv(
        in_path,
        na_values=[""],
        keep_default_na=True,
    )
    with PostgresRepository(dbname="movie_analytics") as conn:
        df.to_sql(
            "watchlist",
            conn,
            if_exists="replace",
            schema="raw",
        )
        logger.info(f"Wrote {len(df)} movies from watchlist")


def transform_watchlist():
    with PostgresRepository(dbname="movie_analytics") as conn:
        df = pd.read_sql_table("watchlist", conn, schema="raw")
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

        df.to_sql("watchlist", conn, if_exists="replace", schema="store")


def archive_input(in_path: Path) -> None:
    raw_backup_output = RAW_DATA_STORAGE / f"{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    raw_backup_output.parent.mkdir(parents=True, exist_ok=True)
    in_path.copy(raw_backup_output)
    logger.info(f"Saved input to {raw_backup_output}")


if __name__ == "__main__":
    args = parse_args()
    in_path = args["in"]
    ingest_raw_watchlist(in_path)
    archive_input(in_path)
