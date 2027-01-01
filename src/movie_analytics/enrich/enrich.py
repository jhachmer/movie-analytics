import argparse
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from movie_analytics import logger
from movie_analytics.api.omdb import OMDbAPIClient
from movie_analytics.database.duckdb import DuckDBRepository, MovieDB


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", help="in file path", required=True, type=Path, dest="in")
    parser.add_argument(
        "--update", help="update info for existing movies", action="store_true", default=False, dest="update"
    )
    args = parser.parse_args()
    return vars(args)


class EnrichCommand:
    def __init__(self, in_path: Path, update: bool = False):
        self.in_path = in_path
        self.update = update

    def _read_movies_to_insert(self) -> pd.DataFrame:
        with DuckDBRepository() as db:
            if self.update:
                return db.read_all_movies_from_watchlist()
            else:
                return db.get_movies_without_metadata(self.in_path)

    def enrich(self):
        df: pd.DataFrame = self._read_movies_to_insert()
        logger.info(f"Found {len(df)} movies to import")
        failed_validations: list[tuple[str, int]] = []
        with DuckDBRepository() as db, OMDbAPIClient() as client:
            logger.info(f"Importing {len(df)} movies")
            for row in df.itertuples(index=False):
                try:
                    movie_data_to_import = MovieDB.model_validate(row, from_attributes=True)
                except ValidationError as e:
                    logger.warning(f"Read invalid movie data: {e}")
                    continue
                if movie := client.get_by_title_and_year(movie_data_to_import.title, movie_data_to_import.year):
                    logger.info(f"Found movie {movie}")
                    db.add_movie_to_db(movie)
                    db.add_movie_to_watchlist(movie)
                else:
                    logger.warning(f"Movie {movie_data_to_import.title} ({movie_data_to_import.year}) not found")
                    failed_validations.append((movie_data_to_import.title, movie_data_to_import.year))

        logger.warning(
            f"Following movies failed to import:\n  - {'\n  - '.join(f'{title} ({year})' for title, year in failed_validations)}"
        )


if __name__ == "__main__":
    args = parse_args()
    in_path: Path = args["in"]
    enrich_command = EnrichCommand(in_path)
    enrich_command.enrich()
