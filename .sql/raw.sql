BEGIN;
    CREATE DATABASE movie_analytics;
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

COMMIT;
