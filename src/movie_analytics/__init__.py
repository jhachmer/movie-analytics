import logging
from logging import getLogger

from movie_analytics.constants import PROCESSED_DATA_STORAGE, RAW_DATA_STORAGE, TSV_STORAGE

logger = getLogger(__name__)
logging.basicConfig(
    format="[movie-analysis] %(asctime)s %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S", level=logging.INFO
)

PROCESSED_DATA_STORAGE.mkdir(parents=True, exist_ok=True)
RAW_DATA_STORAGE.mkdir(parents=True, exist_ok=True)
TSV_STORAGE.mkdir(parents=True, exist_ok=True)
