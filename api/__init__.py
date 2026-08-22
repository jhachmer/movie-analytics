import requests


class TMDbClient:
    base_url: str = "https://api.themoviedb.org/3"

    def __init__(self, api_key):
        self.api_key = api_key

    @property
    def headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
        }

    def search_movie_id(self, title, year):
        params = {
            "query": title,
            "year": year,
        }
        resp = requests.get(url=self.base_url, params=params, headers=self.headers)
        return resp.json()

    def get_movie(self, title, year):
        ...
