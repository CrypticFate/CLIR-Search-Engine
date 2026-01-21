import pandas as pd
import json
import argparse
import sys
import os

# Add parent directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from search_engine.bm25_model import BM25Model
from search_engine.semantic_model import SemanticModel
from search_engine.fuzzy_model import FuzzyModel
from search_engine.query_processor import detect_language, translate_query

def load_data():
    docs = []
    for fpath in ["clean_english.json", "clean_bangla.json"]:
        if os.path.exists(fpath):
            with open(fpath, 'r', encoding='utf-8') as f:
                docs.extend(json.load(f))
    return docs

def calculate_metrics(results, relevant_ids, k=10):
    retrieved_ids = [r['id'] for r in results[:k]]
    
    # Precision@K
    relevant_retrieved = [doc_id for doc_id in retrieved_ids if str(doc_id) in relevant_ids]
    precision = len(relevant_retrieved) / k if k > 0 else 0
    
    # Recall@K matching
    # Note: Recall depends on total relevant in corpus. 
    # Here relevant_ids is the total relevant set.
    recall = len(relevant_retrieved) / len(relevant_ids) if relevant_ids else 0
    
    # MRR
    mrr = 0
    for i, doc_id in enumerate(retrieved_ids):
        if str(doc_id) in relevant_ids:
            mrr = 1 / (i + 1)
            break
            
    return precision, recall, mrr

from search_engine.hybrid_model import HybridModel

def evaluate(models, ground_truth_file="ground_truth.csv"):
    df = pd.read_csv(ground_truth_file)
    docs = load_data()
    
    # Build Indices
    print("Building indices...")
    if 'bm25' in models:
        models['bm25'].build_index(docs)
    if 'fuzzy' in models:
        models['fuzzy'].build_index(docs)
    if 'semantic' in models:
        if models['semantic'].model:
             # Try load or generate
             if not models['semantic'].load_embeddings():
                 models['semantic'].generate_embeddings(docs)
        else:
            print("Semantic model disabled (dependencies missing).")
            
    # Initialize Hybrid
    hybrid = HybridModel(models['bm25'], models['semantic'], models['fuzzy'])

    metrics = {
        'bm25': {'p@5': [], 'r@5': [], 'mrr': []},
        'semantic': {'p@5': [], 'r@5': [], 'mrr': []},
        'fuzzy': {'p@5': [], 'r@5': [], 'mrr': []},
        'hybrid': {'p@5': [], 'r@5': [], 'mrr': []}
    }

    for _, row in df.iterrows():
        query = row['query']
        relevant_ids = str(row['relevant_docs']).split(',')
        relevant_ids = [x.strip() for x in relevant_ids]
        
        print(f"\nEvaluating Query: {query}")
        from search_engine.query_processor import get_bilingual_query
        bilingual_query = get_bilingual_query(query)
        # For semantic, we prefer single language (English if model is English-centric)
        # But for BM25/Fuzzy/Hybrid we use bilingual.
        
        # Evaluate BM25
        if 'bm25' in models:
            res = models['bm25'].search(bilingual_query, k=5)
            p, r, m = calculate_metrics(res, relevant_ids, k=5)
            metrics['bm25']['p@5'].append(p)
            metrics['bm25']['r@5'].append(r)
            metrics['bm25']['mrr'].append(m)
            print(f"BM25 - P@5: {p:.2f}, R@5: {r:.2f}, MRR: {m:.2f}")

        # Evaluate Semantic
        if 'semantic' in models and models['semantic'].model:
            # Simple assumption: Query is English in Ground Truth.
            res = models['semantic'].search(query, k=5)
            p, r, m = calculate_metrics(res, relevant_ids, k=5)
            metrics['semantic']['p@5'].append(p)
            metrics['semantic']['r@5'].append(r)
            metrics['semantic']['mrr'].append(m)
            print(f"Semantic - P@5: {p:.2f}, R@5: {r:.2f}, MRR: {m:.2f}")

        # Evaluate Fuzzy
        if 'fuzzy' in models:
            res = models['fuzzy'].search(bilingual_query, k=5)
            p, r, m = calculate_metrics(res, relevant_ids, k=5)
            metrics['fuzzy']['p@5'].append(p)
            metrics['fuzzy']['r@5'].append(r)
            metrics['fuzzy']['mrr'].append(m)
            print(f"Fuzzy - P@5: {p:.2f}, R@5: {r:.2f}, MRR: {m:.2f}")

        # Evaluate Hybrid
        try:
             res = hybrid.search(bilingual_query, k=5)
             p, r, m = calculate_metrics(res, relevant_ids, k=5)
             metrics['hybrid']['p@5'].append(p)
             metrics['hybrid']['r@5'].append(r)
             metrics['hybrid']['mrr'].append(m)
             print(f"Hybrid - P@5: {p:.2f}, R@5: {r:.2f}, MRR: {m:.2f}")
        except Exception as e:
             print(f"Hybrid Error: {e}")

    # Aggregates
    print("\n--- Final Results ---")
    for model_name, vals in metrics.items():
        if not vals['p@5']: continue
        avg_p = sum(vals['p@5']) / len(vals['p@5'])
        avg_r = sum(vals['r@5']) / len(vals['r@5'])
        avg_mrr = sum(vals['mrr']) / len(vals['mrr'])
        print(f"{model_name.upper()} -> Avg P@5: {avg_p:.3f}, Avg R@5: {avg_r:.3f}, Avg MRR: {avg_mrr:.3f}")

if __name__ == "__main__":
    bm25 = BM25Model()
    semantic = SemanticModel()
    fuzzy = FuzzyModel()
    
    models = {
        'bm25': bm25,
        'semantic': semantic,
        'fuzzy': fuzzy
    }
    
    evaluate(models)
