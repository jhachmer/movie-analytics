import psycopg
from psycopg.rows import dict_row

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

    def insert_raw_movie(self, movie: OMDbMovie): ...

    def insert_movie(self, movie: OMDbMovie): ...

    def add_movie_to_watchlist(self, movie: OMDbMovie): ...


if __name__ == "__main__":
    with PostgresRepository(dbname="movie_analytics") as conn:
        print(conn.ping())
