import os

import dotenv
import requests
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError
from pydantic.alias_generators import to_pascal
from requests import HTTPError

from movie_analytics import logger


class APIResponse(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True, alias_generator=to_pascal)


class Rating(APIResponse):
    source: str
    value: str

    @property
    def score(self) -> float:
        match self.source:
            case "Internet Movie Database":
                return float(self.value.split("/")[0])
            case "Rotten Tomatoes":
                return float(self.value.strip("%"))
            case "Metacritic":
                return float(self.value.split("/")[0])
            case _:
                raise NotImplementedError


class OMDbMovie(APIResponse):
    title: str
    year: str
    rated: str
    released: str
    genre: str
    director: str
    writer: str
    actors: str
    plot: str
    language: str
    country: str
    awards: str
    poster: str
    ratings: list[Rating]
    metascore: str

    runtime: str | None = None
    total_seasons: int | None = Field(default=None, validation_alias=AliasChoices("totalSeasons"))

    imdb_rating: str = Field(validation_alias=AliasChoices("imdbRating"))
    imdb_votes: str = Field(validation_alias=AliasChoices("imdbVotes"))
    imdb_id: str = Field(validation_alias=AliasChoices("imdbID"))

    type: str

    response: str

    def __str__(self):
        return f"{self.title} ({self.year}) <{self.imdb_id}>"

    @staticmethod
    def validate_response(resp: requests.Response):
        try:
            movie = OMDbMovie.model_validate(resp.json())
            logger.info(f"Validated movie: {movie}")
            return movie
        except ValidationError as err:
            logger.error(err)
            raise


class OMDbAPIClient:
    BASE_URL = "http://www.omdbapi.com"
    USER_AGENT = "movie_analytics"

    def __init__(self, api_key: str | None = None):
        if not api_key:
            dotenv.load_dotenv()
            api_key = os.environ.get("API_KEY")
        self.api_key = api_key

    def __enter__(self):
        if self.api_key is None:
            logger.error("API key not set")
            raise AttributeError("envs not configured")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def _send_request(self, params: dict) -> OMDbMovie | None:
        try:
            resp: requests.Response = requests.get(
                f"{self.BASE_URL}/",
                params=params,
                headers={
                    "User-Agent": self.USER_AGENT,
                },
            )
            resp.raise_for_status()
            movie = OMDbMovie.validate_response(resp)
            return movie
        except HTTPError as err:
            logger.error(err)
            return None
        except ValidationError:
            del params["apikey"]
            logger.error(f"Could not validate movie for: {params}")
            return None

    def get_by_imdb_id(
        self,
        imdb_id: str,
    ) -> OMDbMovie | None:
        params = {
            "apikey": self.api_key,
            "i": imdb_id,
        }
        return self._send_request(params)

    def get_by_title_and_year(
        self,
        title: str,
        year: int,
    ) -> OMDbMovie | None:
        params = {
            "apikey": self.api_key,
            "t": title,
            "y": year,
            "type": "movie",
        }
        return self._send_request(params)
