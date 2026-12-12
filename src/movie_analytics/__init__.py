import logging
from logging import getLogger

from movie_analytics.constants import PROCESSED_DATA_STORAGE, RAW_DATA_STORAGE, TSV_STORAGE

logger = getLogger(__name__)
logging.basicConfig(format="[movie-analysis] %(levelname)s: %(message)s", level=logging.INFO)

PROCESSED_DATA_STORAGE.mkdir(parents=True, exist_ok=True)
RAW_DATA_STORAGE.mkdir(parents=True, exist_ok=True)
TSV_STORAGE.mkdir(parents=True, exist_ok=True)
