# 05_src/assignment_chat/service_2/config.py

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "data" / "test.csv"
CHROMA_DIR = BASE_DIR / "chroma_store"
COLLECTION_NAME = "service2_testcsv"


EMBED_MODEL = "text-embedding-3-small"
TOP_K = 5
BATCH_SIZE = 64
DEFAULT_MAX_ROWS = 5000