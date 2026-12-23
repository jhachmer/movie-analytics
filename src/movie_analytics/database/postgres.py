from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from movie_analytics import logger
from movie_analytics.api.omdb import OMDbMovie
from movie_analytics.config import Config
from movie_analytics.database import MovieRepository


class PostgresRepository(MovieRepository):
    def __init__(
        self,
        dbname: str,
        host: str = "localhost",
        port: int = 5432,
        username: str = "postgres",
        password: str = "",
    ):
        self.engine: Engine = create_engine(
            f"postgresql+psycopg://{username}:{password}@{host}:{port}/{dbname}",
            connect_args={"connect_timeout": 10},
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.engine.dispose()

    @classmethod
    def from_config(cls, config: Config):
        return cls(
            host=config.database.host,
            port=config.database.port,
            username=config.database.user,
            password=config.database.password,
            dbname=config.database.dbname,
        )

    def ping(self):
        with self.engine.connect() as conn:
            conn.execute(
                text("""
                SELECT 1
                """)
            )
            logger.info("Pinged database")

    def insert_raw_movie(self, movie: OMDbMovie):
        with self.engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT INTO raw.movies (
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
                        media_type,
                    )
                    VALUES (
                        :imdb_id,
                        :title,
                        :year,
                        :rated,
                        :released,
                        :genre,
                        :director,
                        :writer,
                        :actors,
                        :plot,
                        :language,
                        :country,
                        :awards,
                        :poster,
                        :ratings,
                        :metascore,
                        :runtime,
                        :total_seasons,
                        :imdb_rating,
                        :imdb_votes,
                        :media_type,
                    )
                """),
                {
                    "imdb_id": movie.imdb_id,
                    "title": movie.title,
                    "year": movie.year,
                    "rated": movie.rated,
                    "released": movie.released,
                    "genre": movie.genre,
                    "director": movie.director,
                    "writer": movie.writer,
                    "actors": movie.actors,
                    "plot": movie.plot,
                    "language": movie.language,
                    "country": movie.country,
                    "awards": movie.awards,
                    "poster": movie.poster,
                    "ratings": movie.ratings,
                    "metascore": movie.metascore,
                    "runtime": movie.runtime,
                    "total_seasons": movie.total_seasons,
                    "imdb_rating": movie.imdb_rating,
                    "imdb_votes": movie.imdb_votes,
                    "media_type": movie.type,
                },
            )

    def insert_raw_movies(self, movies: list[OMDbMovie]):
        pass

    def insert_movie(self, movie: OMDbMovie):
        pass

    def insert_movies(self, movies: list[OMDbMovie]):
        pass

    def import_title_basics(
        self,
        file_path: Path,
    ):
        copy_sql = """
            COPY raw.imdb_titles (
                imdb_id,
                title_type,
                primary_title,
                original_title,
                is_adult,
                start_year,
                end_year,
                runtime_minutes,
                genres
            )
            FROM STDIN
            WITH (
                FORMAT TEXT,
                DELIMITER E'\\t',
                NULL '\\N'
            )
        """

        with self.engine.begin() as conn:
            raw_conn = conn.connection.driver_connection

            with raw_conn.cursor().copy(copy_sql) as copy, open(file_path, "rt") as file:
                next(file)  # skip header row

                for i, line in enumerate(file, start=1):
                    if i % 100_000 == 0:
                        logger.info("Imported %s rows", i)

                    copy.write(line)

            logger.info("IMDb import completed")

    def clear_tsv_tables(self):
        with self.engine.begin() as conn:
            conn.execute(
                text("""
                    DELETE FROM raw.imdb_titles
                """)
            )
