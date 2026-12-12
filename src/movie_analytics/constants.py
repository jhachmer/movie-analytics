from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"
PROCESSED_DATA_STORAGE = DATA_FOLDER / "processed"
RAW_DATA_STORAGE = DATA_FOLDER / "raw"
TSV_STORAGE = PROCESSED_DATA_STORAGE / "tsv"
