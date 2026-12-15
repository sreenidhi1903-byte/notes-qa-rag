from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DB_DIR = ROOT / "chroma_db"

COLLECTION_NAME = "notes"
EMBED_MODEL = "all-MiniLM-L6-v2"

CHUNK_SIZE = 800       # characters per chunk
CHUNK_OVERLAP = 150    # characters shared between neighbouring chunks
MIN_PAGE_CHARS = 50    # skip pages with almost no text
