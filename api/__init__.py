import requests


class TMDbClient:
    BASE_URL: str = "https://api.themoviedb.org/3"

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
            url=f"{self.BASE_URL}/search/movie", params=params, headers=self.headers
        )
        response.raise_for_status()
        results = response.json()["results"]
        if not results:
            return None
        return results[0]["id"]

    def get_movie_details(self, movie_id: int) -> dict:
        response = requests.get(
            f"{self.BASE_URL}/movie/{movie_id}",
            params={
                "append_to_response": "credits",
            },
            headers=self.headers,
        )
        response.raise_for_status()
        return response.json()
