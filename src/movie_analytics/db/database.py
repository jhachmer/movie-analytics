import dataclasses
from pathlib import Path
from typing import Self

import duckdb

from movie_analytics.api.models import Movie

DB_PATH = Path(__file__).parent.parent / "data" / "movies.duckdb"


def connect() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_PATH))


def create_tables(conn: duckdb.DuckDBPyConnection):
    conn.execute("""CREATE TABLE IF NOT EXISTS movies (
    title         VARCHAR NOT NULL,
    year          VARCHAR NOT NULL,
    rated         VARCHAR NOT NULL,
    released      VARCHAR NOT NULL,
    genre         VARCHAR NOT NULL,
    director      VARCHAR NOT NULL,
    writer        VARCHAR NOT NULL,
    actors        VARCHAR NOT NULL,
    plot           VARCHAR NOT NULL,
    language      VARCHAR NOT NULL,
    country       VARCHAR NOT NULL,
    awards        VARCHAR NOT NULL,
    poster        VARCHAR NOT NULL,
    metascore     VARCHAR NOT NULL,
    runtime       VARCHAR,
    total_seasons INTEGER,
    imdb_rating   VARCHAR NOT NULL,
    imdb_votes    VARCHAR NOT NULL,
    imdb_id       VARCHAR NOT NULL PRIMARY KEY,
    type          VARCHAR NOT NULL,
    response      VARCHAR NOT NULL
); 
    """)
    conn.execute("""
                 CREATE TABLE IF NOT EXISTS movie_ratings
                 (
                     imdb_id VARCHAR NOT NULL,
                     source  VARCHAR NOT NULL,
                     value   VARCHAR NOT NULL,

                     PRIMARY KEY (imdb_id, source),

                     FOREIGN KEY (imdb_id)
                         REFERENCES movies (imdb_id)
                 );
                 """)


def save_movie_to_database(
    conn: duckdb.DuckDBPyConnection,
    movie: Movie,
) -> tuple | None:
    return conn.execute(
        """
        INSERT INTO movies (
            title, year, rated, released, genre, director, writer,
            actors, plot, language, country, awards, poster,
            metascore, runtime, total_seasons, imdb_rating, imdb_votes,
            imdb_id, type, response
        )
        VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?
        )
        ON CONFLICT (imdb_id) DO NOTHING
        RETURNING imdb_id;
        """,
        [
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
            movie.metascore,
            movie.runtime,
            movie.total_seasons,
            movie.imdb_rating,
            movie.imdb_votes,
            movie.imdb_id,
            movie.type,
            movie.response,
        ],
    ).fetchone()


@dataclasses.dataclass()
class MovieEntry:
    imdb_id: str
    title: str
    year: str


class ExistingMovieLookup:
    def __init__(self, entries: list[MovieEntry]) -> None:
        self.entries = entries
        self._title_years = {(entry.title, entry.year) for entry in entries}

    def exists(self, movie: Movie) -> bool:
        return (movie.title, movie.year) in self._title_years

    @classmethod
    def get_movie_entries(
        cls,
        conn: duckdb.DuckDBPyConnection,
    ) -> Self:
        rows = conn.execute(
            """
            SELECT imdb_id, title, year
            FROM movies
            ORDER BY title
            """
        ).fetchall()

        return cls(
            entries=[
                MovieEntry(imdb_id=imdb_id, title=title, year=year)
                for imdb_id, title, year in rows
            ]
        )
