from database import MovieDatabase
from enrich import OMDbAPIClient

with MovieDatabase() as db:
    db.create_tables()

    with OMDbAPIClient() as client:
        movie = client.get_by_title_and_year("The Thing", 1982)

        assert movie

        db.add_movie_to_db(movie)
