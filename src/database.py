from pathlib import Path

import duckdb

DB_PATH = Path(__file__).parent.parent / "data" / "movies.duckdb"


def connect() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_PATH))
