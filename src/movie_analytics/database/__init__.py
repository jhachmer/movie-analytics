import abc

from movie_analytics.api.omdb import OMDbMovie


class MovieRepository(abc.ABC):
    @abc.abstractmethod
    def insert_raw_movie(self, movie: OMDbMovie):
        raise NotImplementedError

    @abc.abstractmethod
    def insert_raw_movies(self, movies: list[OMDbMovie]):
        raise NotImplementedError

    @abc.abstractmethod
    def insert_movie(self, movie: OMDbMovie):
        raise NotImplementedError

    @abc.abstractmethod
    def insert_movies(self, movies: list[OMDbMovie]):
        raise NotImplementedError
