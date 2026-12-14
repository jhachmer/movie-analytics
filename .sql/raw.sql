CREATE DATABASE movie_analytics;

BEGIN;

    CREATE SCHEMA IF NOT EXISTS raw AUTHORIZATION postgres;

    CREATE TABLE IF NOT EXISTS raw.watchlist
                (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    imdb_id VARCHAR,
                    title VARCHAR NOT NULL,
                    year INTEGER NOT NULL,
                    watched BOOLEAN,
                    genres VARCHAR,
                    suggested_by VARCHAR
                );

    CREATE UNIQUE INDEX IF NOT EXISTS idx_watchlist_title_year ON raw.watchlist (title, year);
    CREATE TABLE IF NOT EXISTS raw.movies (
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
                    media_type VARCHAR(20) NOT NULL DEFAULT 'movie',

                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

                    CHECK (imdb_id ~ '^tt[0-9]{7,}$')
    );

    CREATE TABLE raw.imdb_titles (
                    imdb_id TEXT PRIMARY KEY,
                    title_type TEXT NOT NULL,
                    primary_title TEXT NOT NULL,
                    original_title TEXT NOT NULL,
                    is_adult BOOLEAN NOT NULL,
                    start_year INTEGER,
                    end_year INTEGER,
                    runtime_minutes INTEGER,
                    genres TEXT
    );

    CREATE TABLE raw.imdb_title_aliases (
                    imdb_id TEXT NOT NULL REFERENCES raw.imdb_titles(imdb_id),
                    ordering INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    region TEXT,
                    language TEXT,
                    is_original_title BOOLEAN,
                    PRIMARY KEY (imdb_id, ordering)
    );

    CREATE INDEX idx_imdb_titles_lookup
    ON raw.imdb_titles (
        LOWER(primary_title),
        start_year
    );

    CREATE INDEX idx_imdb_titles_original_lookup
    ON raw.imdb_titles (
        LOWER(original_title),
        start_year
    );

    CREATE INDEX idx_imdb_aliases_lookup
    ON raw.imdb_title_aliases (
        LOWER(title)
    );

COMMIT;
