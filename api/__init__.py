import requests


class TMDbClient:
    base_url: str = "https://api.themoviedb.org/3"

    def __init__(self, READ_ACCESS_TOKEN):
        self.TMDB_READ_ACCESS_TOKEN = READ_ACCESS_TOKEN

    @property
    def headers(self):
        return {
            "Authorization": f"Bearer {self.TMDB_READ_ACCESS_TOKEN}",
            "accept": "application/json",
            "user-agent": "TMDbClient",
        }

    def search_movie_id(self, title, year):
        params = {
            "query": title,
            "year": year,
        }
        response = requests.get(
            url=f"{self.base_url}/search/movie", params=params, headers=self.headers
        )
        response.raise_for_status()
        results = response.json()["results"]
        if not results:
            return None
        return results[0]

    def get_movie(self, title, year): ...
