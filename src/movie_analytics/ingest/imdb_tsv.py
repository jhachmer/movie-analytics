import csv
import gzip
import os
import shutil

import pandas as pd
import requests
from sqlalchemy import text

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
    r.raise_for_status()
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


def load_raw_title_basics() -> None:
    title_basics_chunks = pd.read_csv(
        TSV_STORAGE / "title.basics.tsv",
        sep="\t",
        na_values="\\N",
        quoting=csv.QUOTE_NONE,
        chunksize=200_000,
    )
    with PostgresRepository(dbname="movie_analytics").engine.begin() as conn:
        total = 0
        for i, chunk in enumerate(title_basics_chunks):
            chunk.to_sql("imdb_title_basics", conn, schema="raw", if_exists="replace" if i == 0 else "append")
            total += len(chunk)
            logger.info(f"Processed {total} records")
        logger.info(f"Created {total} title.basics records")


def load_raw_title_akas() -> None:
    title_akas_chunks = pd.read_csv(
        TSV_STORAGE / "title.akas.tsv",
        sep="\t",
        na_values="\\N",
        quoting=csv.QUOTE_NONE,
        chunksize=200_000,
    )
    with PostgresRepository(dbname="movie_analytics").engine.begin() as conn:
        total = 0
        for i, chunk in enumerate(title_akas_chunks):
            chunk.to_sql("imdb_title_akas", conn, schema="raw", if_exists="replace" if i == 0 else "append")
            total += len(chunk)
            logger.info(f"Processed {total} records")
        logger.info(f"Created {total} title.akas records")


def transform_title_basics() -> None:
    with PostgresRepository(dbname="movie_analytics").engine.begin() as conn:
        chunks = pd.read_sql_table(
            "imdb_title_basics",
            conn,
            schema="raw",
            chunksize=200_000,
        )
        total = 0
        for i, chunk in enumerate(chunks):
            chunk = (
                chunk[chunk["titleType"] == "movie"]
                .rename(
                    columns={
                        "startYear": "year",
                        "runtimeMinutes": "runtime_minutes",
                        "primaryTitle": "primary_title",
                        "originalTitle": "original_title",
                    }
                )
                .drop(columns=["titleType", "isAdult", "endYear"])
                .astype({"year": "Int64", "runtime_minutes": "Int64"})
                .set_index("tconst")
            )
            chunk.to_sql(
                "title_basics",
                conn,
                schema="store",
                if_exists="replace" if i == 0 else "append",
            )
            total += len(chunk)
            logger.info(f"Processed {total} title_basics records")
        logger.info(f"Wrote {total} title_basics records to store")


def transform_title_akas() -> None:
    total = 0

    with PostgresRepository(dbname="movie_analytics").engine.begin() as conn:
        chunks = pd.read_sql_table(
            "imdb_title_akas",
            conn,
            schema="raw",
            chunksize=200_000,
        )
        for i, chunk in enumerate(chunks):
            chunk = (
                chunk[chunk["types"].isin(["original", "imdbDisplay"])]
                .drop(columns="types")
                .rename(columns={"isOriginalTitle": "is_original_title"})
                .astype({"is_original_title": "boolean"})
                .set_index("titleId")
            )
            chunk.to_sql(
                "title_akas",
                conn,
                schema="store",
                if_exists="replace" if i == 0 else "append",
            )
            total += len(chunk)
            logger.info(f"Processed {total} title_akas records")

    logger.info(f"Wrote {total} title_akas records to store")


def build_title_lookup() -> None:
    with PostgresRepository(dbname="movie_analytics").engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS store.title_lookup"))
        conn.execute(
            text("""
            CREATE TABLE store.title_lookup AS
            SELECT tconst, lower(primary_title) AS search_title, year
            FROM store.title_basics
            UNION
            SELECT tconst, lower(original_title), year
            FROM store.title_basics
            UNION
            SELECT b.tconst, lower(a.title), b.year
            FROM store.title_akas a
            JOIN store.title_basics b ON b.tconst = a."titleId"
        """)
        )
        conn.execute(text("CREATE INDEX ON store.title_lookup (search_title, year)"))


def find_imdb_ids(title: str, year: int) -> list[str]:
    query = text("""
        SELECT DISTINCT tconst FROM store.title_lookup
        WHERE search_title = lower(:title) AND year = :year
    """)
    with PostgresRepository(dbname="movie_analytics").engine.connect() as conn:
        return list(conn.execute(query, {"title": title, "year": year}).scalars())


def import_tsv():
    download_and_unzip_tsv_files()
    load_raw_title_basics()
    load_raw_title_akas()
    transform_title_basics()
    transform_title_akas()
    build_title_lookup()


if __name__ == "__main__":
    import_tsv()
