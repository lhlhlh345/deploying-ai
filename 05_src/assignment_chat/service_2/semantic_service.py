import pandas as pd
import chromadb

from config import CSV_PATH, CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL, TOP_K
from embedder import embed_query


def query_csv_semantic(question: str, top_k: int = TOP_K) -> str:
    if not CHROMA_DIR.exists():
        return (
            "Chroma store not found. Build it first:\n"
            "  python 05_src/assignment_chat/service_2/build_index.py"
        )

    if not CSV_PATH.exists():
        return f"CSV not found at: {CSV_PATH}"

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    q_emb = embed_query(question, model=EMBED_MODEL)

    res = collection.query(
        query_embeddings=[q_emb],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    dists = res.get("distances", [[]])[0]

    if not docs:
        return "No relevant matches found."

    df = pd.read_csv(CSV_PATH)

    lines = [
        f"Semantic matches for: **{question}**",
        f"Top {min(top_k, len(docs))} results:",
        "",
    ]

    for i, (meta, dist) in enumerate(zip(metas, dists), start=1):
        row_index = meta.get("row_index")
        score = f"distance={float(dist):.4f}" if dist is not None else "distance=N/A"

        if row_index is not None and 0 <= int(row_index) < len(df):
            row = df.iloc[int(row_index)].to_dict()
            preview_items = list(row.items())[:6]
            preview = ", ".join([f"{k}={v}" for k, v in preview_items if pd.notna(v)])
            lines.append(f"{i}) row_{row_index} ({score}) → {preview}")
        else:
            lines.append(f"{i}) ({score}) → {docs[i-1][:200]}...")

    return "\n".join(lines)