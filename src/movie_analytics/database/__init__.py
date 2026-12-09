import abc

import pandas as pd

from api import Movie


class MovieRepository(abc.ABC):
    @abc.abstractmethod
    def create_tables(self):
        raise NotImplementedError

    @abc.abstractmethod
    def get_movies_without_metadata(self) -> pd.DataFrame:
        raise NotImplementedError

    @abc.abstractmethod
    def add_movie_to_db(self, movie: Movie):
        raise NotImplementedError

    @abc.abstractmethod
    def add_movie_to_watchlist(self, movie: Movie):
        raise NotImplementedError
