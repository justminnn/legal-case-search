from __future__ import annotations

import pickle
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

DATA_DIR = Path(__file__).parent / "data"
MODEL_NAME = "jhgan/ko-sroberta-multitask"
TEXT_PREVIEW_LEN = 250


@lru_cache(maxsize=1)
def _load_resources() -> tuple[SentenceTransformer, faiss.Index, pd.DataFrame]:
    model = SentenceTransformer(MODEL_NAME)
    index = faiss.read_index(str(DATA_DIR / "faiss_index.bin"))
    with open(DATA_DIR / "metadata.pkl", "rb") as f:
        metadata = pickle.load(f)
    return model, index, metadata


def search_cases(query: str, top_k: int = 5) -> list[dict]:
    model, index, metadata = _load_resources()

    embedding = model.encode([query], normalize_embeddings=True)
    embedding = np.array(embedding, dtype=np.float32)

    scores, indices = index.search(embedding, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:
            continue
        row = metadata.iloc[idx]
        text = str(row["text"])
        preview = text[:TEXT_PREVIEW_LEN]
        if len(text) > TEXT_PREVIEW_LEN:
            preview += "…"
        results.append(
            {
                "case_id": row["precedent_id"],
                "tax_type": row["precedent_category"],
                "doc_type": row["doc_type"],
                "similarity": float(score),
                "text_preview": preview,
            }
        )
    return results
