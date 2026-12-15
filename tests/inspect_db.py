import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import chromadb
from config import DB_DIR, COLLECTION_NAME

client = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection(COLLECTION_NAME)
print("Total chunks:", collection.count())

sample = collection.get(limit=10, include=["documents", "metadatas"])
for doc, meta in zip(sample["documents"], sample["metadatas"]):
    print("\n---", meta)
    print(doc)
