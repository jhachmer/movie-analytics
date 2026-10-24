import json
from pathlib import Path

import duckdb

from enrich import Movie

DB_PATH = Path(__file__).parent.parent / "data" / "movies.duckdb"


class MovieDatabase:
    def __init__(self, db_path: Path = DB_PATH):
        self._db_path = db_path
        self._conn = duckdb.connect(str(self._db_path))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._conn.close()

    def create_tables(self):
        def create_watchlist_table(conn):
            conn.execute("""
                         CREATE TABLE IF NOT EXISTS watchlist
                         (
                             id INTEGER PRIMARY KEY AUTOINCREMENT,
                             title VARCHAR,
                             year INTEGER,
                             watched BOOLEAN,
                             genres VARCHAR,
                             suggested_by VARCHAR,
                         );
                         """)

        def create_metadata_table(conn):
            conn.execute("""
                            CREATE TABLE IF NOT EXISTS movies (
                                imdb_id VARCHAR PRIMARY KEY,
                                title VARCHAR NOT NULL,
                                year VARCHAR,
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
                         """)

        create_watchlist_table(self._conn)
        create_metadata_table(self._conn)

    def read_movies_without_metadata(self):
        movies = self._conn.execute("""
                              SELECT w.title,
                                     w.year
                              FROM watchlist AS w
                                       LEFT JOIN movie_metadata AS m
                                                 ON w.title = m.watchlist_title
                                                     AND w.year = m.watchlist_year
                              WHERE m.watchlist_title IS NULL
                              """).fetchall()
        return movies

    def temp_watchlist_table(self):
        self._conn.execute("""
                     CREATE
                     OR REPLACE TEMP TABLE incoming AS
                     SELECT TRIM(Title) AS title,
                            TRY_CAST(Year AS INTEGER) AS year,
                        CAST("Watched?" AS BOOLEAN) AS watched,
                        Genre AS genres,
                        "Suggested by" AS suggested_by
                     FROM read_csv_auto('data/raw/movies.csv')
                     """)

    def merge_into_persistent_watchlist(self):
        self._conn.execute("""
                     INSERT INTO watchlist BY NAME
                     SELECT title, year, watched, suggested_by
                     FROM incoming
                     ON CONFLICT (title, year) DO
                     UPDATE SET
                         watched = EXCLUDED.watched,
                         suggested_by = EXCLUDED.suggested_by;
                     """)

    def add_movie_to_db(self, movie: Movie):
        INSERT_MOVIE = """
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
            ON CONFLICT (imdb_id) DO UPDATE;
        """

        self._conn.execute(
            INSERT_MOVIE,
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
                json.dumps(
                    [rating.model_dump(by_alias=True) for rating in movie.ratings]
                ),
                movie.metascore,
                movie.runtime,
                movie.total_seasons,
                movie.imdb_rating,
                movie.imdb_votes,
                movie.type,
            ],
        )
