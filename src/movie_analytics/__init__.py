import os

from dotenv import load_dotenv

from movie_analytics.api.omdb import APIClient

if __name__ == "__main__":
    load_dotenv(verbose=True)
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    with APIClient(api_key, base_url) as client:
        mov = client.get_by_imdb_id("tt4925292")
        print(mov)
