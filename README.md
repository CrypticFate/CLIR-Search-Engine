# Cross-Lingual Information Retrieval (CLIR) System

This project implements a CLIR system capable of retrieving Bengali and English news articles using queries in either language. It features a **Hybrid Retrieval Model** combining lexical (BM25), semantic (Embeddings), and fuzzy matching.

## Features
- **Bilingual Query Expansion**: Automatically translates and expands queries (e.g., "Rice" -> "Rice ভাত") to find documents in both languages.
- **Hybrid Ranking**: Combines BM25 scores (Reciprocal Rank), Semantic Cosine Similarity, and Fuzzy logic for robust results.
- **Custom Scrapers**: Targeted scrapers for *The Daily Star* and *Jugantor*.

## Installation
1.  **Clone the repository**:
    ```bash
    git clone <repo_url>
    cd <repo_dir>
    ```
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: `sentence-transformers` and `torch` are required for Semantic Search.*

## Usage
### 1. Run Search CLI
The main entry point is `search.py`.
```bash
python search.py
```
Type your query (e.g., "Election", "পে স্কেল") and press Enter.

### 2. Run Evaluation
To verify performance against the Ground Truth dataset:
```bash
python evaluation/evaluate.py
```

## Architecture
- `scraper/`: Scripts for data collection.
- `processing/`: Data cleaning and normalization.
- `search_engine/`:
    - `bm25_model.py`: Lexical search.
    - `semantic_model.py`: Embedding-based search (`all-MiniLM-L6-v2`).
    - `fuzzy_model.py`: Typo handling.
    - `hybrid_model.py`: Score fusion.
- `evaluation/`: Ground truth and metrics calculation.

## Results
On a test set of 40 documents and 4 query types, the system achieved **100% Recall (Recall@5 = 1.0)** using the Hybrid approach.
