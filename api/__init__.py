import os

import requests
from dotenv import load_dotenv
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError
from pydantic.alias_generators import to_pascal

from log import logger


class APIResponse(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True, populate_by_name=True, alias_generator=to_pascal
    )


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


class Movie(APIResponse):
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
    total_seasons: int | None = Field(
        default=None, validation_alias=AliasChoices("totalSeasons")
    )

    imdb_rating: str = Field(validation_alias=AliasChoices("imdbRating"))
    imdb_votes: str = Field(validation_alias=AliasChoices("imdbVotes"))
    imdb_id: str = Field(validation_alias=AliasChoices("imdbID"))

    type: str

    response: str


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


if __name__ == "__main__":
    load_dotenv(verbose=True)
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    with APIClient(api_key, base_url) as client:
        mov = client.get_by_imdb_id("tt4925292")
        print(mov)
