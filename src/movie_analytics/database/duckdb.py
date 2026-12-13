import json
from pathlib import Path

import duckdb
import pandas as pd
from pydantic import BaseModel

from movie_analytics.api import OMDbMovie
from movie_analytics.constants import DATA_FOLDER
from movie_analytics.database import MovieRepository

DB_PATH = DATA_FOLDER / "movies.duckdb"


class MovieDB(BaseModel):
    title: str
    year: int


class DuckDBRepository(MovieRepository):
    def __init__(self, db_path: Path = DB_PATH):
        self._db_path = db_path
        self._conn = duckdb.connect(str(self._db_path))
        self.create_tables()
        self._unnest_genres()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._conn.close()

    @property
    def conn(self):
        return self._conn

    def create_tables(self):
        def create_watchlist_table(conn):
            conn.execute("CREATE SEQUENCE IF NOT EXISTS watchlist_id_seq START 1;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS watchlist
                (
                    id INTEGER PRIMARY KEY DEFAULT nextval('watchlist_id_seq'),
                    imdb_id VARCHAR,
                    title VARCHAR,
                    year INTEGER,
                    watched BOOLEAN,
                    genres VARCHAR,
                    suggested_by VARCHAR,
                );
                """
            )
            conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_watchlist_title_year ON watchlist (title, year);")

        def create_metadata_table(conn):
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS movies (
                    imdb_id VARCHAR PRIMARY KEY,
                    title VARCHAR NOT NULL,
                    year VARCHAR NOT NULL,
                    rated VARCHAR,
                    released VARCHAR,
                    genre VARCHAR,
                    director VARCHAR,
                    writer VARCHAR,
                    actors VARCHAR,
                    plot VARCHAR,
                    language VARCHAR,
                    country VARCHAR,
                    awards VARCHAR,
                    poster VARCHAR,
                    ratings JSON,
                    metascore VARCHAR,
                    runtime VARCHAR,
                    total_seasons INTEGER,
                    imdb_rating VARCHAR,
                    imdb_votes VARCHAR,
                    type VARCHAR
                );
                """
            )

        create_watchlist_table(self._conn)
        create_metadata_table(self._conn)

    def read_movies_without_metadata(self) -> pd.DataFrame:
        df = self._conn.execute(
            """
            SELECT w.title,
                   w.year
            FROM watchlist AS w
                     LEFT JOIN movies AS m
                               ON w.title = m.title
                                   AND w.year = m.year
            WHERE m.title IS NULL
            """
        ).fetchdf()

        return df

    def read_all_movies_from_watchlist(self) -> pd.DataFrame:
        df = self._conn.execute(
            """
            SELECT w.title,
                    w.year
            FROM watchlist
            """
        ).fetchdf()
        return df

    def _temp_watchlist_table(self, parquet_path: Path):
        self._conn.execute(
            f"""
            CREATE
            OR REPLACE TEMP TABLE incoming AS
            SELECT TRIM(Title) AS title,
                   TRY_CAST(Year AS INTEGER) AS year,
               CAST("watched" AS BOOLEAN) AS watched,
               genres AS genres,
               "suggested_by" AS suggested_by
            FROM read_parquet('{parquet_path.as_posix()}')
            """
        )

    def _merge_into_persistent_watchlist(self):
        self._conn.execute(
            """
            INSERT INTO watchlist BY NAME
            SELECT title, year, watched, suggested_by
            FROM incoming
            ON CONFLICT (title, year) DO
            UPDATE SET
                watched = EXCLUDED.watched,
                suggested_by = EXCLUDED.suggested_by;
            """
        )

    def get_movies_without_metadata(self, parquet_path: Path) -> pd.DataFrame:
        self._temp_watchlist_table(parquet_path)
        self._merge_into_persistent_watchlist()
        return self.read_movies_without_metadata()

    def add_movie_to_watchlist(self, movie: OMDbMovie):
        result = self._conn.execute(
            """
            UPDATE watchlist
            SET imdb_id = ?
            WHERE title = ?
            AND year = ?
            """,
            [
                movie.imdb_id,
                movie.title,
                movie.year,
            ],
        ).fetchone()
        print(result)

    def add_movie_to_db(self, movie: OMDbMovie):
        insert_query = """
            INSERT INTO movies (
                imdb_id,
                title,
                year,
                rated,
                released,
                genre,
                director,
                writer,
                actors,
                plot,
                language,
                country,
                awards,
                poster,
                ratings,
                metascore,
                runtime,
                total_seasons,
                imdb_rating,
                imdb_votes,
                type
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?
            )
            ON CONFLICT (imdb_id) DO UPDATE SET
                title = EXCLUDED.title,
                year = EXCLUDED.year,
                rated = EXCLUDED.rated,
                released = EXCLUDED.released,
                genre = EXCLUDED.genre,
                director = EXCLUDED.director,
                writer = EXCLUDED.writer,
                actors = EXCLUDED.actors,
                plot = EXCLUDED.plot,
                language = EXCLUDED.language,
                country = EXCLUDED.country,
                awards = EXCLUDED.awards,
                poster = EXCLUDED.poster,
                ratings = EXCLUDED.ratings,
                metascore = EXCLUDED.metascore,
                runtime = EXCLUDED.runtime,
                total_seasons = EXCLUDED.total_seasons,
                imdb_rating = EXCLUDED.imdb_rating,
                imdb_votes = EXCLUDED.imdb_votes,
                type = EXCLUDED.type;
            """

        self._conn.execute(
            insert_query,
            [
                movie.imdb_id,
                movie.title,
                movie.year,
                movie.rated,
                movie.released,
                movie.genre,
                movie.director,
                movie.writer,
                movie.actors,
                movie.plot,
                movie.language,
                movie.country,
                movie.awards,
                movie.poster,
                json.dumps([rating.model_dump(by_alias=True) for rating in movie.ratings]),
                movie.metascore,
                movie.runtime,
                movie.total_seasons,
                movie.imdb_rating,
                movie.imdb_votes,
                movie.type,
            ],
        )

    def _unnest_genres(self):
        self._conn.execute(
            """
            CREATE OR REPLACE TABLE movie_genres AS
            SELECT
                imdb_id,
                TRIM(g) AS genre
            FROM movies,
                UNNEST(string_split(genre, ',')) AS t(g);
            """
        )
