import abc

from movie_analytics.api import Movie


class MovieRepository(abc.ABC):
    @abc.abstractmethod
    def create_tables(self):
        raise NotImplementedError

    @abc.abstractmethod
    def add_movie_to_db(self, movie: Movie):
        raise NotImplementedError

    @abc.abstractmethod
    def add_movie_to_watchlist(self, movie: Movie):
        raise NotImplementedError
