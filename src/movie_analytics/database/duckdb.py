from pathlib import Path

import duckdb
from pydantic import BaseModel

from movie_analytics.api.omdb import OMDbMovie
from movie_analytics.constants import DATA_FOLDER
from movie_analytics.database import MovieRepository

DB_PATH = DATA_FOLDER / "movies.duckdb"


class MovieDB(BaseModel):
    title: str
    year: int


class DuckDBRepository(MovieRepository):
    def insert_raw_movie(self, movie: OMDbMovie):
        pass

    def insert_raw_movies(self, movies: list[OMDbMovie]):
        pass

    def insert_movie(self, movie: OMDbMovie):
        pass

    def insert_movies(self, movies: list[OMDbMovie]):
        pass

    def __init__(self, db_path: Path = DB_PATH):
        self._db_path = db_path
        self._conn = duckdb.connect(str(self._db_path))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def close(self):
        self._conn.close()

    @property
    def conn(self):
        return self._conn
