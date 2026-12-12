BEGIN;

    CREATE SCHEMA IF NOT EXISTS store AUTHORIZATION postgres;

    CREATE TABLE store.watchlist_entries (
        watchlist_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

        movie_id BIGINT NOT NULL UNIQUE REFERENCES movies(movie_id)
            ON DELETE CASCADE,

        watched BOOLEAN NOT NULL DEFAULT FALSE,
        suggested_by TEXT,
        added_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );

    CREATE TABLE store.movies (
        movie_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        imdb_id VARCHAR(20) UNIQUE NOT NULL,

        title TEXT NOT NULL,

        release_year INTEGER,
        release_date DATE,

        runtime_minutes INTEGER,
        rated VARCHAR(20),

        plot TEXT,
        poster_url TEXT,

        media_type VARCHAR(20) NOT NULL DEFAULT 'movie',

        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );

    CREATE TABLE store.genres (
        genre_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name VARCHAR(100) UNIQUE NOT NULL
    );

    CREATE TABLE store.movie_genres (
        imdb_id BIGINT REFERENCES movies(imdb_id)
            ON DELETE CASCADE,

        genre_id BIGINT REFERENCES genres(genre_id)
            ON DELETE CASCADE,

        PRIMARY KEY (imdb_id, genre_id)
    );

    CREATE TABLE store.people (
        person_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name TEXT NOT NULL
    );

    CREATE TABLE store.movie_credits (
        imdb_id BIGINT REFERENCES movies(imdb_id)
            ON DELETE CASCADE,

        person_id BIGINT REFERENCES people(person_id)
            ON DELETE CASCADE,

        role VARCHAR(30) NOT NULL,
        character_name TEXT,

        PRIMARY KEY (imdb_id, person_id, role, character_name)
    );

    CREATE TABLE store.movie_ratings (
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

    CREATE TABLE store.countries (
        country_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name TEXT UNIQUE NOT NULL
    );

    CREATE TABLE store.movie_countries (
        imdb_id BIGINT REFERENCES movies(imdb_id)
            ON DELETE CASCADE,
        country_id BIGINT REFERENCES countries(country_id)
            ON DELETE CASCADE,
        PRIMARY KEY (imdb_id, country_id)
    );

COMMIT;