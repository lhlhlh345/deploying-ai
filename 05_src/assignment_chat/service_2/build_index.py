# 05_src/assignment_chat/service_2/build_index.py
# Full script with a DEFAULT max rows cap set to 5000

import os
from typing import List, Dict, Any

import pandas as pd
import chromadb

from config import CSV_PATH, CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL, BATCH_SIZE

from embedder import embed_texts


def row_to_document(row: pd.Series) -> str:
    parts = []
    for col, val in row.items():
        if pd.isna(val):
            continue
        parts.append(f"{col}: {val}")
    return " | ".join(parts)


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found at: {CSV_PATH}")

    print(f"[Service2] Reading CSV: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)
    if df.empty:
        raise ValueError("CSV is empty.")

    # -----------------------------
    # Default cap: 5000 rows
    # -----------------------------
    DEFAULT_MAX_ROWS = 5000

    max_rows_env = os.getenv("SERVICE2_MAX_ROWS", "").strip()
    if max_rows_env:
        try:
            max_rows = int(max_rows_env)
        except ValueError:
            max_rows = DEFAULT_MAX_ROWS
    else:
        max_rows = DEFAULT_MAX_ROWS

    if len(df) > max_rows:
        print(f"[Service2] CSV has {len(df):,} rows. Sampling first {max_rows:,} rows for indexing.")
        df = df.head(max_rows)
    else:
        print(f"[Service2] CSV has {len(df):,} rows. Indexing all rows.")

    documents: List[str] = []
    metadatas: List[Dict[str, Any]] = []
    ids: List[str] = []

    for i, row in df.iterrows():
        documents.append(row_to_document(row))
        metadatas.append({"row_index": int(i)})
        ids.append(f"row_{i}")

    print(f"[Service2] Prepared {len(documents):,} documents")
    print(f"[Service2] Embedding model: {EMBED_MODEL}")

    embeddings: List[List[float]] = []
    for start in range(0, len(documents), BATCH_SIZE):
        batch = documents[start:start + BATCH_SIZE]
        end = start + len(batch) - 1
        print(f"[Service2] Embedding batch {start}..{end}")
        embeddings.extend(embed_texts(batch, model=EMBED_MODEL))

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[Service2] Creating/loading Chroma store: {CHROMA_DIR}")

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    # Clear existing to avoid duplicates
    try:
        existing = collection.get(include=[])
        existing_ids = existing.get("ids", [])
        if existing_ids:
            print(f"[Service2] Clearing existing {len(existing_ids):,} entries...")
            collection.delete(ids=existing_ids)
    except Exception:
        pass

    print(f"[Service2] Adding {len(ids):,} docs to Chroma...")
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    print("[Service2] ✅ Index built successfully.")
    print(f"[Service2] Persisted at: {CHROMA_DIR}")


if __name__ == "__main__":
    main()