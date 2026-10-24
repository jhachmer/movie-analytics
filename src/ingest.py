import argparse
from pathlib import Path

import polars as pl


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--in", help="in file path", required=True, type=Path, dest="in"
    )
    parser.add_argument(
        "--dest", help="destination path", required=True, type=Path, dest="dest"
    )
    args = parser.parse_args()
    return vars(args)


def ingest_watchlist(in_path: Path, dest_path: Path):
    df = pl.read_csv(
        in_path,
        schema_overrides={
            "Watched?": pl.Boolean,
            "Year": pl.Int64,
        },
        null_values="",
    )

    df = df.rename(
        {
            "Watched?": "watched",
            "Title": "title",
            "Year": "year",
            "Genre": "genres",
            "Suggested by": "suggested_by",
        }
    )

    df = df.with_columns(
        pl.col("title").str.strip_chars(),
        pl.col("genres").str.strip_chars(),
        pl.col("suggested_by").str.strip_chars(),
    )

    if df["title"].is_null().any():
        raise ValueError("Some movies have no title")

    if df["title"].str.len_chars().eq(0).any():
        raise ValueError("Some movies have an empty title")

    invalid_years = df.filter(
        pl.col("year").is_not_null()
        & ((pl.col("year") < 1888) | (pl.col("year") > 2100))
    )

    if not invalid_years.is_empty():
        raise ValueError("Found an implausible release year")

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(dest_path)


if __name__ == "__main__":
    args = parse_args()
    in_path = args["in"]
    dest_path = args["dest"]
    ingest_watchlist(in_path, dest_path)
