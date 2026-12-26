import gzip
import os
import shutil

import pandas as pd
import requests

from movie_analytics import logger
from movie_analytics.constants import TSV_STORAGE
from movie_analytics.database.postgres import PostgresRepository

IMDB_TSV_BASE_URL = "https://datasets.imdbws.com"


IMDB_TSV_FILES: list[str] = [
    "title.akas.tsv.gz",
    "title.basics.tsv.gz",
    # "name.basics.tsv.gz",
    # "title.crew.tsv.gz",
    # "title.episode.tsv.gz",
    # "title.principals.tsv.gz",
    # "title.ratings.tsv.gz",
]


def download_and_extract(url: str, dest: str):
    r = requests.get(url, stream=True)
    with open(dest, "wb") as f:
        shutil.copyfileobj(r.raw, f)
    with gzip.open(dest, "rb") as f_in, open(dest.replace(".gz", ""), "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    os.remove(dest)


def download_and_unzip_tsv_files():
    for name in IMDB_TSV_FILES:
        logger.info(f"Downloading {name}...")
        dest_path = TSV_STORAGE / name
        download_and_extract(f"{IMDB_TSV_BASE_URL}/{name}", str(dest_path))
        logger.info(f"Loaded {name}")


def import_tsv(conn):
    title_basics = pd.read_csv(
        TSV_STORAGE / "title.basics.tsv",
        sep="\t",
        na_values="\\N",
        dtype={"startYear": "Int64", "runtimeMinutes": "Int64"},
    )
    title_basics = title_basics[title_basics["titleType"] == "movie"]
    title_basics = title_basics.rename(
        columns={
            "startYear": "year",
            "runtimeMinutes": "runtime_minutes",
            "primaryTitle": "primary_title",
            "originalTitle": "original_title",
        }
    )
    title_basics = title_basics.drop(["titleType", "isAdult", "endYear"], axis=1)
    title_basics = title_basics.astype({"year": int, "runtimeMinutes": int})

    logger.info(f"Importing {len(title_basics)} title.basics records to database...")
    with conn:
        title_basics.to_sql("imdb_title_basics", conn, schema="raw", if_exists="replace")
        logger.info(f"Created {len(title_basics)} title.basics records")
    logger.info("Done.")


if __name__ == "__main__":
    download_and_unzip_tsv_files()
    with PostgresRepository(dbname="movie_analytics") as db_conn:
        import_tsv(db_conn)
