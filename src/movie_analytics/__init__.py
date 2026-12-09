import logging
from logging import getLogger

logger = getLogger(__name__)
logging.basicConfig(format="[movie-analysis] %(levelname)s: %(message)s", level=logging.INFO)
