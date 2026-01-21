import sys
import os
import argparse
import time

# Add parent directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from search_engine.query_processor import detect_language, translate_query
from search_engine.bm25_model import BM25Model
from search_engine.semantic_model import SemanticModel
from search_engine.fuzzy_model import FuzzyModel
import json

def load_data():
    docs = []
    # Load clean data
    for fpath in ["clean_english.json", "clean_bangla.json"]:
        if os.path.exists(fpath):
            with open(fpath, 'r', encoding='utf-8') as f:
                docs.extend(json.load(f))
    return docs

from search_engine.hybrid_model import HybridModel

def main():
    parser = argparse.ArgumentParser(description="CLIR Search Engine")
    parser.add_argument("query", nargs="?", help="Search query")
    parser.add_argument("--index", action="store_true", help="Build/Rebuild indices")
    args = parser.parse_args()

    print("Loading models...")
    bm25_model = BM25Model()
    semantic_model = SemanticModel()
    fuzzy_model = FuzzyModel()
    hybrid_model = HybridModel(bm25_model, semantic_model, fuzzy_model)
    
    docs = load_data()
    if not docs:
        print("No documents found. Please run scrapers first.")
        return

    # Load or Build Index
    print(f"Loaded {len(docs)} documents.")
    
    # Build light indices
    bm25_model.build_index(docs)
    fuzzy_model.build_index(docs)

    if args.index:
        if semantic_model.model:
            semantic_model.generate_embeddings(docs)
            semantic_model.save_embeddings()
    else:
        if semantic_model.model:
            if not semantic_model.load_embeddings():
                print("Semantic embeddings not found. Generating...")
                semantic_model.generate_embeddings(docs)
                semantic_model.save_embeddings()
            
    if not args.query:
        # Interactive mode
        while True:
            try:
                query = input("\nEnter query (or 'exit'): ")
                if query.lower() == 'exit':
                    break
                process_search(query, bm25_model, semantic_model, fuzzy_model, hybrid_model)
            except KeyboardInterrupt:
                break
    else:
        process_search(args.query, bm25_model, semantic_model, fuzzy_model, hybrid_model)

def process_search(query, bm25_model, semantic_model, fuzzy_model, hybrid_model):
    lang = detect_language(query)
    print(f"Detected Language: {lang}")
    
    # Generate Bilingual Query for Lexical/Fuzzy Search
    from search_engine.query_processor import get_bilingual_query
    bilingual_query = get_bilingual_query(query)
    print(f"Bilingual Query: {bilingual_query}")
        
    # Search
    print("\n--- BM25 Results ---")
    bm25_results = bm25_model.search(bilingual_query, k=5)
    for r in bm25_results:
        print(f"- {r['title']} (ID: {r.get('id')})")
        
    print("\n--- Semantic Results ---")
    if semantic_model.model:
        # Semantic models (multilingual) usually prefer the original query 
        # or the one they were fine-tuned on. 
        # sentence-transformers/all-MiniLM-L6-v2 is English dominated?
        # If using multilingual model, original is fine.
        # If using English model, we need English query.
        # Let's use English part of query if possible?
        # For now, let's stick to using the Translated-to-English query if BN, else Original.
        from search_engine.query_processor import translate_query
        semantic_query = query
        if lang == 'bn':
             semantic_query = translate_query(query, target_lang='en')
             
        semantic_results = semantic_model.search(semantic_query, k=5)
        for r in semantic_results:
            print(f"- {r['title']} (Score: {r.get('semantic_score', 0.0):.4f})")
    else:
        print("Semantic search disabled.")
        
    print("\n--- Fuzzy Results ---")
    # Fuzzy on bilingual might match both
    fuzzy_results = fuzzy_model.search(bilingual_query, k=3)
    for r in fuzzy_results:
        print(f"- {r['title']} (Score: {r.get('fuzzy_score')})")
        
    print("\n--- Hybrid Results (Recommended) ---")
    # Hybrid should probably take the best components?
    # We pass the bilingual query to hybrid, which passes it to BM25/Fuzzy
    # But Semantic needs specific handling?
    # HybridModel calls .search() on sub-models. 
    # Current HybridModel naive implementation passes same query to all.
    # We should update HybridModel to handle this or pass bilingual query and let Semantic handle it?
    # If we pass "Rice চাল" to Semantic, it might be weird.
    # It's better to update HybridModel to allow specific queries per model, 
    # OR just use bilingual for all (Embedding of "Rice <Space> চাল" might be okay?).
    # Let's try bilingual for all for simplicity first.
    hybrid_results = hybrid_model.search(bilingual_query, k=5)
    for r in hybrid_results:
        print(f"- {r['title']} (Score: {r.get('final_score', 0.0):.4f})")
        
    # TODO: Hybrid ranking

if __name__ == "__main__":
    main()
