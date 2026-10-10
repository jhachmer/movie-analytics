import os

from dotenv import load_dotenv

from movie_analytics.api.omdb import APIClient

import logging
from logging import getLogger

logger = getLogger(__name__)
logging.basicConfig(format="%(levelname)s:%(message)s", level=logging.DEBUG)


if __name__ == "__main__":
    load_dotenv(verbose=True)
    api_key = os.getenv("API_KEY")
    base_url = os.getenv("BASE_URL")
    with APIClient(api_key, base_url) as client:
        mov = client.get_by_imdb_id("tt4925292")
        print(mov)
