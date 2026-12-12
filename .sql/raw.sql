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

    CREATE TABLE genres (
        genre_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name VARCHAR(100) UNIQUE NOT NULL
    );

    CREATE TABLE movie_genres (
        imdb_id BIGINT REFERENCES movies(imdb_id)
            ON DELETE CASCADE,

        genre_id BIGINT REFERENCES genres(genre_id)
            ON DELETE CASCADE,

        PRIMARY KEY (imdb_id, genre_id)
    );

    CREATE TABLE people (
        person_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name TEXT NOT NULL
    );

    CREATE TABLE movie_credits (
        imdb_id BIGINT REFERENCES movies(imdb_id)
            ON DELETE CASCADE,

        person_id BIGINT REFERENCES people(person_id)
            ON DELETE CASCADE,

        role VARCHAR(30) NOT NULL,
        character_name TEXT,

        PRIMARY KEY (imdb_id, person_id, role, character_name)
    );

    CREATE TABLE movie_ratings (
        rating_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

        imdb_id BIGINT NOT NULL REFERENCES movies(imdb_id)
            ON DELETE CASCADE,

        source VARCHAR(100) NOT NULL,
        rating NUMERIC(5, 2) NOT NULL,
        rating_max NUMERIC(5, 2) NOT NULL DEFAULT 10,

        vote_count BIGINT,

        retrieved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

        CHECK (rating >= 0),
        CHECK (rating_max > 0),
        CHECK (rating <= rating_max)
    );

    CREATE TABLE countries (
        country_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name TEXT UNIQUE NOT NULL
    );

    CREATE TABLE movie_countries (
        imdb_id BIGINT REFERENCES movies(imdb_id)
            ON DELETE CASCADE,
        country_id BIGINT REFERENCES countries(country_id)
            ON DELETE CASCADE,
        PRIMARY KEY (imdb_id, country_id)
    );
COMMIT;
