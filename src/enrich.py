import argparse
from pathlib import Path

import pandas as pd

from api import OMDbAPIClient
from logger import logger
from moviedb import MovieDatabase


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", help="in file path", required=True, type=Path, dest="in")
    args = parser.parse_args()
    return vars(args)


class EnrichCommand:
    def __init__(self, in_path: Path):
        self.in_path = in_path

    def _read_movies_to_insert(self) -> pd.DataFrame:
        with MovieDatabase() as db:
            df = db.get_movies_without_metadata(self.in_path)
            return df

    def enrich(self):
        df: pd.DataFrame = self._read_movies_to_insert()
        df = df[["title", "year", "watched", "suggested_by"]]
        print(df.head())

        with MovieDatabase() as db, OMDbAPIClient() as client:
            for row in df.itertuples(index=False):
                print(row)
                movie = client.get_by_title_and_year(row.title, row.year)
                assert movie
                logger.info(f"Found movie {movie}")
                db.add_movie_to_db(movie)


if __name__ == "__main__":
    args = parse_args()
    in_path = Path(args["in"])
    enrich_command = EnrichCommand(in_path)
    enrich_command.enrich()
