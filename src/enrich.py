import argparse
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from api import OMDbAPIClient
from logger import logger
from moviedb import MovieDatabase, MovieDB


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", help="in file path", required=True, type=Path, dest="in")
    args = parser.parse_args()
    return vars(args)


# TODO: Update API info for existing movies
class EnrichCommand:
    def __init__(self, in_path: Path):
        self.in_path = in_path

    def _read_movies_to_insert(self) -> pd.DataFrame:
        with MovieDatabase() as db:
            return db.get_movies_without_metadata(self.in_path)

    def enrich(self):
        df: pd.DataFrame = self._read_movies_to_insert()
        logger.info(f"Found {len(df)} movies to import")
        with MovieDatabase() as db, OMDbAPIClient() as client:
            for row in df.itertuples(index=False):
                try:
                    movie_data_to_import = MovieDB.model_validate(row, from_attributes=True)
                except ValidationError as e:
                    logger.warning(f"Read invalid movie data: {e}")
                    continue
                if movie := client.get_by_title_and_year(movie_data_to_import.title, movie_data_to_import.year):
                    logger.info(f"Found movie {movie}")
                    db.add_movie_to_db(movie)


if __name__ == "__main__":
    args = parse_args()
    in_path: Path = args["in"]
    enrich_command = EnrichCommand(in_path)
    enrich_command.enrich()
