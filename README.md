<<<<<<< HEAD
# 세금 판례 검색기 (Tax Case Finder)

A semantic search web application for Korean tax court precedents. Enter a natural-language query and the system retrieves the most relevant cases by meaning—not just keyword matching.

> **Disclaimer:** This tool is a research aid for finding tax precedents. It does not constitute legal advice.

---

## Project Overview

Tax professionals and researchers often need to find precedents that match a factual or legal situation, even when the exact wording differs from the source documents. **세금 판례 검색기** addresses this by combining a Korean sentence embedding model with a FAISS vector index over a corpus of tax case texts.

Users type a query in plain Korean (for example, *"부가가치세 매입세액 불공제"*), and the app returns the top matching cases with metadata and a text preview. The UI is built with Streamlit; search logic is isolated in a dedicated module so the engine can be reused or extended independently of the frontend.

---

## Features

- **Semantic search** — Finds precedents by meaning using `jhgan/ko-sroberta-multitask`, a Korean RoBERTa model fine-tuned for semantic similarity tasks.
- **Fast retrieval** — Precomputed embeddings and a FAISS index enable sub-second search over a large case corpus.
- **Rich result cards** — Each result shows case ID, tax category (세목), document type, similarity score, and a preview of the case text.
- **Clean separation of concerns** — `app.py` handles the Streamlit UI; `search_engine.py` owns model loading, indexing, and search.
- **Cached resources** — Model, index, and metadata are loaded once per process and reused across queries.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| UI | [Streamlit](https://streamlit.io/) 1.58 |
| Embeddings | [Sentence Transformers](https://www.sbert.net/) 5.5 + `jhgan/ko-sroberta-multitask` |
| Vector search | [FAISS](https://github.com/facebookresearch/faiss) (CPU) |
| Data handling | pandas, NumPy |
| Runtime | Python 3.11+, PyTorch |

---

## Architecture

The application follows a simple two-layer design: a presentation layer (`app.py`) and a search engine layer (`search_engine.py`) backed by prebuilt data artifacts.

```mermaid
flowchart LR
    User([User]) --> UI[app.py<br/>Streamlit UI]
    UI --> SE[search_engine.py<br/>search_cases]
    SE --> Model[SentenceTransformer<br/>ko-sroberta-multitask]
    SE --> FAISS[FAISS Index<br/>faiss_index.bin]
    SE --> Meta[Metadata<br/>metadata.pkl]
    Model --> Embed[Query embedding]
    Embed --> FAISS
    FAISS --> Meta
    Meta --> Results[List of case dicts]
    Results --> UI
```

### Search flow

1. The user submits a query through the Streamlit text input.
2. `app.py` calls `search_cases(query, top_k=5)`.
3. `search_engine.py` encodes the query into a normalized embedding vector.
4. FAISS performs approximate nearest-neighbor search against the prebuilt index.
5. Result indices are joined with `metadata.pkl` to produce structured dictionaries.
6. `app.py` renders each result as a styled card.

### Project structure

```
tax-case-finder-web/
├── app.py              # Streamlit UI and result rendering
├── search_engine.py    # Model, FAISS index, and search_cases()
├── data/
│   ├── faiss_index.bin # Prebuilt FAISS vector index
│   ├── metadata.pkl    # Case metadata (ID, category, text, etc.)
│   ├── embeddings.npy  # Source embeddings (offline build artifact)
│   └── train_cases.*   # Raw training/corpus data
└── README.md
```

### `search_cases` API

```python
from search_engine import search_cases

results = search_cases("양도소득세 비과세 요건", top_k=5)
# [
#   {
#     "case_id": "...",
#     "tax_type": "...",
#     "doc_type": "...",
#     "similarity": 0.8234,
#     "text_preview": "..."
#   },
#   ...
# ]
```

---

## Getting Started

### Prerequisites

- Python 3.11 or later
- ~500 MB disk space for data artifacts
- Internet access on first run (to download the embedding model from Hugging Face)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd tax-case-finder-web

# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# Install dependencies
pip install streamlit sentence-transformers faiss-cpu pandas numpy torch
```

### Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. Enter a query and click **검색** to search.

---

## Screenshots

> Add screenshots to `docs/screenshots/` and update the paths below.

| Home | Search results |
|------|----------------|
| ![Home screen](docs/screenshots/home.png) | ![Search results](docs/screenshots/results.png) |

*Placeholder — capture screenshots after running `streamlit run app.py` and save them to `docs/screenshots/`.*

---

## Future Improvements

- **Filters** — Narrow results by tax type (세목), document type, or date range.
- **Full-text view** — Expand a result to read the complete precedent text in-app.
- **Hybrid search** — Combine semantic retrieval with keyword/BM25 scoring for higher precision.
- **Reranking** — Add a cross-encoder reranker on top of FAISS candidates.
- **REST API** — Expose `search_cases` via FastAPI for integration with other tools.
- **Deployment** — Containerize with Docker and deploy to Streamlit Community Cloud or a cloud VM.
- **Index pipeline** — Add a script to rebuild embeddings and the FAISS index when the corpus is updated.
- **Evaluation** — Measure retrieval quality with labeled query–case pairs and track metrics over time.

---

## License

Specify a license before public distribution. If none is set, all rights are reserved by the project owner.
