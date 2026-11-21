import duckdb
import pandas as pd


def genre_distribution(
    conn: duckdb.DuckDBPyConnection,
) -> pd.DataFrame:
    return conn.execute("""
        SELECT
            genre,
            COUNT(*) AS movie_count
        FROM movie_genres
        GROUP BY genre
        ORDER BY movie_count DESC;
    """).fetchdf()
