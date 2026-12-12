import gzip
import os
import shutil

import requests

from movie_analytics import logger
from movie_analytics.constants import TSV_STORAGE

IMDB_TSV_BASE_URL = "https://datasets.imdbws.com"


IMDB_TSV_FILES: list[str] = [
    "name.basics.tsv.gz",
    "title.akas.tsv.gz",
    "title.basics.tsv.gz",
    "title.crew.tsv.gz",
    "title.episode.tsv.gz",
    "title.principals.tsv.gz",
    "title.ratings.tsv.gz",
]


def download_and_extract(url: str, dest: str):
    r = requests.get(url, stream=True)
    with open(dest, "wb") as f:
        shutil.copyfileobj(r.raw, f)
    with gzip.open(dest, "rb") as f_in, open(dest.replace(".gz", ""), "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    os.remove(dest)


def run_import():
    for name in IMDB_TSV_FILES:
        logger.info(f"Downloading {name}...")
        dest_path = TSV_STORAGE / name
        download_and_extract(f"{IMDB_TSV_BASE_URL}/{name}", str(dest_path))
        logger.info(f"Loaded {name}")


if __name__ == "__main__":
    run_import()
