import requests


class TMDbClient:
    def __init__(self, api_key):
        self.api_key = api_key

    def get_movie(self, title, year):

        resp = requests.get()
        ...
