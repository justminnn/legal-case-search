from pathlib import Path

import faiss
import numpy as np
import pandas as pd
import pickle
import streamlit as st
from sentence_transformers import SentenceTransformer

DATA_DIR = Path(__file__).parent / "data"
MODEL_NAME = "jhgan/ko-sroberta-multitask"
TOP_K = 5
TEXT_PREVIEW_LEN = 400


@st.cache_resource
def load_search_resources() -> tuple[SentenceTransformer, faiss.Index, pd.DataFrame]:
    model = SentenceTransformer(MODEL_NAME)
    index = faiss.read_index(str(DATA_DIR / "faiss_index.bin"))
    with open(DATA_DIR / "metadata.pkl", "rb") as f:
        metadata = pickle.load(f)
    return model, index, metadata


def search(query: str, model: SentenceTransformer, index: faiss.Index, metadata: pd.DataFrame) -> list[dict]:
    embedding = model.encode([query], normalize_embeddings=True)
    embedding = np.array(embedding, dtype=np.float32)

    scores, indices = index.search(embedding, TOP_K)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0:
            continue
        row = metadata.iloc[idx]
        text = str(row["text"])
        results.append(
            {
                "case_id": row["precedent_id"],
                "tax_type": row["precedent_category"],
                "doc_type": row["doc_type"],
                "similarity": float(score),
                "text_preview": text[:TEXT_PREVIEW_LEN],
            }
        )
    return results


def render_result_card(result: dict) -> None:
    with st.container(border=True):
        col1, col2 = st.columns(2)
        col1.markdown(f"**사건 ID:** {result['case_id']}")
        col2.markdown(f"**유사도 점수:** {result['similarity']:.4f}")
        col3, col4 = st.columns(2)
        col3.markdown(f"**세목:** {result['tax_type']}")
        col4.markdown(f"**문서 유형:** {result['doc_type']}")
        st.markdown(f"**판례 본문 일부:** {result['text_preview']}")


st.title("세금 판례 검색기")
st.write("자연어 세금 판례 검색")

query = st.text_input("검색어를 입력하세요", placeholder="예: 부가가치세 매입세액 불공제")

if st.button("검색"):
    if not query.strip():
        st.warning("검색어를 입력해 주세요.")
    else:
        with st.spinner("검색 중..."):
            model, index, metadata = load_search_resources()
            results = search(query.strip(), model, index, metadata)

        if not results:
            st.info("검색 결과가 없습니다.")
        else:
            st.subheader("검색 결과")
            for result in results:
                render_result_card(result)
