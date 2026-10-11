from urllib.error import HTTPError

import requests
from pydantic import ValidationError

from movie_analytics.api.models import Movie
from movie_analytics import logger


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

    def _validate_response(self, resp: requests.Response):
        try:
            movie = Movie.model_validate(resp.json())
            logger.info(f"Validated movie: {movie}")
            return movie
        except ValidationError as err:
            logger.error(err)
            return None

    def get_by_imdb_id(
        self,
        imdb_id: str,
    ) -> Movie | None:
        try:
            resp: requests.Response = requests.get(
                f"{self.base_url}/",
                params={
                    "apikey": self.api_key,
                    "i": imdb_id,
                },
            )
            resp.raise_for_status()
        except HTTPError as err:
            logger.error(err)
            return None
        return self._validate_response(resp)

    def get_by_title_and_year(self, title: str, year: str,) -> Movie | None:
        try:
            resp: requests.Response = requests.get(
                f"{self.base_url}/",
                params={
                    "apikey": self.api_key,
                    "t": title,
                    "y": year,
                    "type": "movie",
                }
            )
            resp.raise_for_status()
        except HTTPError as err:
            logger.error(err)
            return None
        return self._validate_response(resp)