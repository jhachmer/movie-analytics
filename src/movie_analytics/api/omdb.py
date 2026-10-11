import os
from urllib.error import HTTPError

import requests

from movie_analytics import logger
from movie_analytics.api.models import Movie


class OMDbAPIClient:
    BASE_URL = "http://www.omdbapi.com"
    USER_AGENT = "Movie Analytics"

    def __init__(self, api_key: str | None = None):
        if not api_key:
            api_key = os.environ.get("API_KEY")
        self.api_key = api_key

    def __enter__(self):
        if self.api_key is None:
            logger.error("API key not set")
            raise AttributeError("envs not configured")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def _send_request(self, params: dict) -> Movie | None:
        try:
            resp: requests.Response = requests.get(
                f"{self.BASE_URL}/",
                params=params,
                headers={
                    "User-Agent": self.USER_AGENT,
                },
            )
            resp.raise_for_status()
        except HTTPError as err:
            logger.error(err)
            return None
        return Movie.validate_response(resp)

    def get_by_imdb_id(
        self,
        imdb_id: str,
    ) -> Movie | None:
        params = {
            "apikey": self.api_key,
            "i": imdb_id,
        }
        return self._send_request(params)

    def get_by_title_and_year(
        self,
        title: str,
        year: str,
    ) -> Movie | None:
        params = {
            "apikey": self.api_key,
            "t": title,
            "y": year,
            "type": "movie",
        }
        return self._send_request(params)
