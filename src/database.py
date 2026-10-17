from pathlib import Path

import duckdb

DB_PATH = Path(__file__).parent.parent / "data" / "movies.duckdb"


def connect() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_PATH))


def create_tables(conn):
    conn.execute("""
                     CREATE TABLE IF NOT EXISTS watchlist 
                     (
                        title VARCHAR,
                        year INTEGER,
                        watched BOOLEAN,
                        genres VARCHAR,
                        suggested_by VARCHAR,
                        PRIMARY KEY (title, year)
                         );
                         """)


def read_watchlist(conn):
    movies = conn.execute("""
                          SELECT w.title,
                                 w.year
                          FROM watchlist AS w
                                   LEFT JOIN movie_metadata AS m
                                             ON w.title = m.watchlist_title
                                                 AND w.year = m.watchlist_year
                          WHERE m.watchlist_title IS NULL
                          """).fetchall()
    return movies


def temp_watchlist_table(conn):
    conn.execute("""
                 CREATE
                 OR REPLACE TEMP TABLE incoming AS
                 SELECT TRIM(Title) AS title,
                        TRY_CAST(Year AS INTEGER) AS year,
                    CAST("Watched?" AS BOOLEAN) AS watched,
                    Genre AS genres,
                    "Suggested by" AS suggested_by
                 FROM read_csv_auto('data/raw/movies.csv')
                 """)


def merge_into_persistent_watchlist(conn):
    conn.execute("""
                 INSERT INTO watchlist BY NAME
                 SELECT title, year, watched, genres, suggested_by
                 FROM incoming
                 ON CONFLICT (title, year) DO
                 UPDATE SET
                     watched = EXCLUDED.watched,
                     genres = EXCLUDED.genres,
                     suggested_by = EXCLUDED.suggested_by;
                 """)
