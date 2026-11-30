import argparse
import sys

from api import OMDbAPIClient
from database.duckdb import DuckDBRepository
from logger import logger


def parse_args():
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("--imdb-id", action="store", type=str, required=True, dest="imdb_id")
    return vars(arg_parser.parse_args())


def manually_add_to_db(imdb_id: str):
    logger.info(f"Looking for imdb id {imdb_id}...")
    client = OMDbAPIClient()
    movie = client.get_by_imdb_id(imdb_id)
    if not movie:
        logger.error(f"Could not find a movie for {imdb_id=}")
        sys.exit(1)

    logger.info(f"Found movie {movie} for id {imdb_id}")
    add = str(input("Do you want to add this to the database? [y/N]: "))
    if add.lower() == "y":
        with DuckDBRepository() as db:
            db.add_movie_to_db(movie)
            db.add_movie_to_watchlist(movie)
    else:
        logger.info("Not adding. Exiting...")
        sys.exit(0)


if __name__ == "__main__":
    args = parse_args()
    imdb_id: str = args.get("imdb_id")
    if not imdb_id:
        logger.warning("No ID given. Exiting...")
        sys.exit(1)
    manually_add_to_db(imdb_id)
