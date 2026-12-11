BEGIN;

    CREATE SCHEMA IF NOT EXISTS movie_analytics AUTHORIZATION postgres;

    CREATE SEQUENCE IF NOT EXISTS movie_analytics.watchlist_id_seq START 1;
    CREATE TABLE IF NOT EXISTS movie_analytics.watchlist
                (
                    id INTEGER PRIMARY KEY DEFAULT nextval('watchlist_id_seq'),
                    imdb_id VARCHAR,
                    title VARCHAR,
                    year INTEGER,
                    watched BOOLEAN,
                    genres VARCHAR,
                    suggested_by VARCHAR
                );
    CREATE UNIQUE INDEX IF NOT EXISTS idx_watchlist_title_year ON movie_analytics.watchlist (title, year);
    CREATE TABLE IF NOT EXISTS movie_analytics.movies (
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
COMMIT;
