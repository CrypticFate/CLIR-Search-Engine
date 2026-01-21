from collections import defaultdict

class HybridModel:
    def __init__(self, bm25_model, semantic_model, fuzzy_model):
        self.bm25 = bm25_model
        self.semantic = semantic_model
        self.fuzzy = fuzzy_model
        
    def normalize(self, scores):
        if not scores:
            return {}
        min_s = min(scores.values())
        max_s = max(scores.values())
        if max_s == min_s:
            return {k: 1.0 for k in scores}
            
        return {k: (v - min_s) / (max_s - min_s) for k, v in scores.items()}

    def search(self, query, weights={'bm25': 0.4, 'semantic': 0.4, 'fuzzy': 0.2}, k=10):
        # Get results from all component models
        # We need identifying info (like ID) to merge.
        # Current models return dicts with 'id'.
        
        # 1. BM25
        bm25_res = self.bm25.search(query, k=k*2) # Fetch more candidates
        # Convert to ID -> score map. 
        # Wait, BM25Model.search currently returns list of docs, rank_bm25 doesn't give score easily in my wrapper.
        # I need to update BM25Model to return score.
        # Actually I can't easily get score from my current BM25 wrapper without re-tokenizing in loop?
        # Let's assume rank based score: 1/rank? Or update BM25Model.
        
        # 2. Semantic
        semantic_res = self.semantic.search(query, k=k*2)
        
        # 3. Fuzzy
        fuzzy_res = self.fuzzy.search(query, k=k*2)
        
        all_docs = {} # id -> doc object
        scores = defaultdict(float)
        
        # Collect BM25
        # Hack: Since I didn't verify BM25 scores, let's use reciprocal rank for now or 
        # better: Update BM25Model to return scores. 
        # I will do Reciprocal Rank for now to avoid breaking changes mid-flight.
        # Score = 1 / (rank + 1)
        for i, doc in enumerate(bm25_res):
            did = doc['id']
            all_docs[did] = doc
            scores[did] += weights['bm25'] * (1 / (i + 1))
            
        # Collect Semantic
        # semantic_res has 'semantic_score' which is cosine sim.
        for doc in semantic_res:
            did = doc['id']
            all_docs[did] = doc
            scores[did] += weights['semantic'] * doc.get('semantic_score', 0)
            
        # Collect Fuzzy
        # fuzzy_res has 'fuzzy_score' (0-100). Normalize to 0-1.
        for doc in fuzzy_res:
            did = doc['id']
            all_docs[did] = doc
            scores[did] += weights['fuzzy'] * (doc.get('fuzzy_score', 0) / 100.0)
            
        # Sort by total score
        sorted_ids = sorted(scores, key=scores.get, reverse=True)[:k]
        
        results = []
        for did in sorted_ids:
            doc = all_docs[did]
            doc_with_score = doc.copy()
            doc_with_score['final_score'] = scores[did]
            results.append(doc_with_score)
            
        return results
