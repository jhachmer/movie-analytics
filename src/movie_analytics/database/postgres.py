from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from movie_analytics import TSV_STORAGE, logger
from movie_analytics.api import OMDbMovie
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
        self.connection_params = {
            "dbname": dbname,
            "host": host,
            "port": port,
            "user": username,
            "password": password,
            "connect_timeout": 10,
        }
        self.conn: psycopg.Connection | None = None

    def __enter__(self):
        self.conn = psycopg.connect(
            **self.connection_params,
            row_factory=dict_row,
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def _get_connection(self) -> psycopg.Connection:
        if self.conn is None or self.conn.closed:
            raise RuntimeError("Repository is not connected")

        return self.conn

    def ping(self):
        with self._get_connection() as conn:
            try:
                cur = conn.execute("SELECT 1")
                cur.fetchall()
                return True
            except psycopg.OperationalError:
                return False

    def insert_raw_movie(self, movie: OMDbMovie):
        pass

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

        # first line in imdb dataset tsv is a header row
        with open(file_path, "rt") as file:
            next(file)

            with self.conn.transaction():
                with self.conn.cursor().copy(copy_sql) as copy:
                    for i, line in enumerate(file, start=1):
                        if i % 1000 == 0:
                            logger.info(f"Inserting row {i}")
                        copy.write(line)
                    logger.info("Finished reading file")

                logger.info("COPY finished")

            logger.info("Transaction committed")


if __name__ == "__main__":
    with PostgresRepository(dbname="movie_analytics") as pg_repo:
        pg_repo.import_title_basics(TSV_STORAGE / "title.basics.tsv")
