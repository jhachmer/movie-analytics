import requests
from pydantic import ValidationError

from movie_analytics.api.models import Movie
from movie_analytics.log import logger


class APIClient:
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url

    def __enter__(self):
        if self.api_key is None or self.base_url is None:
            raise AttributeError("envs not configured")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def get_by_imdb_id(
        self,
        imdb_id: str,
    ) -> Movie | None:
        resp: requests.Response = requests.get(
            f"{self.base_url}/",
            params={
                "apikey": self.api_key,
                "i": imdb_id,
            },
        )
        try:
            movie = Movie.model_validate(resp.json())
            logger.info(movie)
            return movie
        except ValidationError as err:
            logger.error(err)
            return None
