import shutil
import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from config import (
    DATA_DIR, DB_DIR, COLLECTION_NAME, EMBED_MODEL,
    CHUNK_SIZE, CHUNK_OVERLAP, MIN_PAGE_CHARS,
)


def load_pdf_pages(path):
    """Yield (page_number, text) for every page of one PDF."""
    reader = PdfReader(path)
    for page_number, page in enumerate(reader.pages, start=1):
        yield page_number, page.extract_text() or ""


def chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks, breaking at spaces where possible."""
    text = " ".join(text.split())  # collapse newlines and repeated spaces
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            last_space = text.rfind(" ", start, end)
            if last_space > start + size // 2:
                end = last_space
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
        # move forward to the next word boundary so a chunk never starts mid-word
        if text[start - 1] != " ":
            next_space = text.find(" ", start)
            if next_space == -1 or next_space >= end:
                start = end
            else:
                start = next_space + 1
    return chunks


def build_chunks():
    """Read every PDF in data/ and return parallel lists of ids, texts, metadatas."""
    ids, texts, metadatas = [], [], []
    pdf_files = sorted(DATA_DIR.glob("*.pdf"))
    if not pdf_files:
        raise SystemExit(f"No PDFs found in {DATA_DIR}")

    for pdf_path in pdf_files:
        file_chunks = 0
        for page_number, page_text in load_pdf_pages(pdf_path):
            if len(page_text.strip()) < MIN_PAGE_CHARS:
                continue
            for chunk_index, chunk in enumerate(chunk_text(page_text)):
                ids.append(f"{pdf_path.name}-p{page_number}-c{chunk_index}")
                texts.append(chunk)
                metadatas.append({"source": pdf_path.name, "page": page_number})
                file_chunks += 1
        print(f"{pdf_path.name}: {file_chunks} chunks")
    return ids, texts, metadatas


def main():
    ids, texts, metadatas = build_chunks()
    print(f"\nTotal chunks: {len(texts)}")

    print("Creating embeddings (first run may take a moment)...")
    model = SentenceTransformer(EMBED_MODEL, device="cpu")
    embeddings = model.encode(
        texts, batch_size=32, show_progress_bar=True, normalize_embeddings=True
    ).tolist()

    # Start fresh each run so we never store duplicates
    if DB_DIR.exists():
        shutil.rmtree(DB_DIR)
    client = chromadb.PersistentClient(path=str(DB_DIR))
    collection = client.create_collection(
        name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )
    collection.add(
        ids=ids, documents=texts, embeddings=embeddings, metadatas=metadatas
    )
    print(f"\nStored {collection.count()} chunks in {DB_DIR}")


if __name__ == "__main__":
    main()
