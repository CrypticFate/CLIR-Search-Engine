try:
    from sentence_transformers import SentenceTransformer, util
    import torch
except ImportError:
    SentenceTransformer = None
    torch = None
    print("Warning: torch/sentence-transformers not found. Semantic Search will be disabled.")
import os

class SemanticModel:
    def __init__(self, model_name='sentence-transformers/all-MiniLM-L6-v2'):
        # using a small model for speed/memory, can swap for LaBSE
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            print(f"Error loading model {model_name}: {e}")
            self.model = None
            
        self.corpus_embeddings = None
        self.documents = [] # list of dicts
        
    def generate_embeddings(self, documents):
        """
        documents: list of dicts with 'id', 'title', 'body'
        """
        self.documents = documents
        if self.model is None:
            print("Semantic Model not loaded. Skipping generation.")
            return

        texts = [f"{doc.get('title', '')} {doc.get('body', '')}" for doc in documents]
        
        print("Generating embeddings... this might take a while.")
        # If corpus is huge, batching is needed. sentence-transformers handles it by default usually
        self.corpus_embeddings = self.model.encode(texts, convert_to_tensor=True, show_progress_bar=True)
        print(f"Embeddings generated for {len(documents)} documents.")
        
    def save_embeddings(self, filepath="corpus_embeddings.pt"):
        if self.corpus_embeddings is not None and self.documents:
            torch.save({'embeddings': self.corpus_embeddings, 'docs': self.documents}, filepath)
            print(f"Embeddings saved to {filepath}")
            
    def load_embeddings(self, filepath="corpus_embeddings.pt"):
        if os.path.exists(filepath):
            data = torch.load(filepath)
            self.corpus_embeddings = data['embeddings']
            self.documents = data['docs']
            print(f"Loaded embeddings for {len(self.documents)} documents.")
            return True
        return False

    def search(self, query, k=10):
        if self.model is None or self.corpus_embeddings is None:
            return []
            
        query_embedding = self.model.encode(query, convert_to_tensor=True)
        
        # Semantic Search using Cosine Similarity
        cos_scores = util.cos_sim(query_embedding, self.corpus_embeddings)[0]
        top_results = torch.topk(cos_scores, k=min(k, len(self.documents)))
        
        results = []
        for score, idx in zip(top_results[0], top_results[1]):
            doc = self.documents[idx]
            # Add score to doc for hybrid ranking later
            doc_with_score = doc.copy()
            doc_with_score['semantic_score'] = score.item()
            results.append(doc_with_score)
            
        return results

if __name__ == "__main__":
    # Test (will fail if torch not installed yet)
    try:
        sm = SemanticModel()
        dummy_docs = [
            {"id": 1, "title": "Rice prices", "body": "Market is high"},
            {"id": 2, "title": "Football", "body": "Game on"},
        ]
        sm.generate_embeddings(dummy_docs)
        res = sm.search("cost of food")
        for r in res:
            print(f"{r['title']} ({r['semantic_score']:.4f})")
    except Exception as e:
        print(f"Semantic Test Skipped/Failed: {e}")
