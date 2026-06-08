import streamlit as st

from search_engine import search_cases

st.set_page_config(page_title="세금 판례 검색기", layout="wide")

st.markdown(
    """
    <style>
    .result-card {
        background: #ffffff;
        border: 1px solid #e2e6ea;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        color: #1f2937 !important;
    }
    .result-card .rank-badge {
        display: inline-block;
        background: #1f4e79;
        color: #ffffff !important;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 0.25rem 0.65rem;
        border-radius: 6px;
        margin-bottom: 0.75rem;
        letter-spacing: 0.03em;
    }
    .result-card .meta-label {
        color: #6b7280 !important;
        font-size: 0.85rem;
        margin-bottom: 0.15rem;
    }
    .result-card .meta-value {
        color: #111827 !important;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
    }
    .result-card .text-preview {
        color: #374151 !important;
        font-size: 0.95rem;
        line-height: 1.6;
        margin-top: 0.5rem;
    }
    .disclaimer {
        color: #9ca3af;
        font-size: 0.85rem;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #374151;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_result_card(rank: int, result: dict) -> None:
    st.markdown(
        f"""
        <div class="result-card">
            <div class="rank-badge">TOP {rank}</div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 0.5rem;">
                <div>
                    <div class="meta-label">사건 ID</div>
                    <div class="meta-value">{result["case_id"]}</div>
                </div>
                <div>
                    <div class="meta-label">세목</div>
                    <div class="meta-value">{result["tax_type"]}</div>
                </div>
                <div>
                    <div class="meta-label">문서 유형</div>
                    <div class="meta-value">{result["doc_type"]}</div>
                </div>
                <div>
                    <div class="meta-label">유사도 점수</div>
                    <div class="meta-value">{result["similarity"]:.4f}</div>
                </div>
            </div>
            <div class="meta-label">판례 본문 일부</div>
            <div class="text-preview">{result["text_preview"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.title("세금 판례 검색기")
st.markdown(
    "자연어로 세금 판례를 검색할 수 있는 보조 도구입니다. "
    "검색어를 입력하면 의미 기반으로 유사한 판례를 찾아 보여줍니다."
)

search_col, _ = st.columns([3, 1])
with search_col:
    query = st.text_input("검색어를 입력하세요", placeholder="예: 부가가치세 매입세액 불공제")

if st.button("검색", type="primary"):
    if not query.strip():
        st.warning("검색어를 입력해 주세요.")
    else:
        with st.spinner("검색 중..."):
            results = search_cases(query.strip())

        if not results:
            st.info("검색 결과가 없습니다.")
        else:
            st.subheader("검색 결과")
            for rank, result in enumerate(results, start=1):
                render_result_card(rank, result)

st.markdown(
    '<p class="disclaimer">본 서비스는 판례 검색 보조 도구이며 법률 자문이 아닙니다.</p>',
    unsafe_allow_html=True,
)
