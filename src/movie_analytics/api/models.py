from pydantic import AliasChoices, BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_pascal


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

    def __str__(self):
        return f"{self.title} ({self.year}) <{self.imdb_id}>"