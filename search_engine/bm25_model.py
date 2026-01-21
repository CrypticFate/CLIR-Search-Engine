from rank_bm25 import BM25Okapi
import re
import json

class BM25Model:
    def __init__(self):
        self.bm25 = None
        self.documents = [] # List of dicts
        self.doc_map = {} # ID -> Doc
        
    def tokenize(self, text):
        text = str(text).lower()
        # Remove punctuation, keep alphanumerics and Bangla chars
        text = re.sub(r'[^\w\s\u0980-\u09FF]', '', text) 
        return text.split()

    def build_index(self, documents):
        """
        documents: list of dicts with 'id', 'title', 'body'
        """
        self.documents = documents
        self.doc_map = {doc['id']: doc for doc in documents}
        
        tokenized_corpus = []
        for doc in documents:
            content = f"{doc.get('title', '')} {doc.get('body', '')}"
            tokenized_corpus.append(self.tokenize(content))
            
        self.bm25 = BM25Okapi(tokenized_corpus)
        print(f"BM25 Index built for {len(documents)} documents.")

    def search(self, query, k=10):
        if not self.bm25:
            return []
            
        tokenized_query = self.tokenize(query)
        # Get top-n scores
        # rank_bm25 has get_top_n
        top_docs = self.bm25.get_top_n(tokenized_query, self.documents, n=k)
        
        # We might want scores too.
        scores = self.bm25.get_scores(tokenized_query)
        # Zip and sort manually if we need ID + Score
        # But get_top_n returns documents.
        
        # Let's return documents with added score (if possible/efficient) or just docs
        return top_docs

if __name__ == "__main__":
    # Test
    bm25 = BM25Model()
    dummy_docs = [
        {"id": 1, "title": "Rice prices soar in Dhaka", "body": "The market is unstable."},
        {"id": 2, "title": "Cricket match today", "body": "Bangladesh vs India."},
        {"id": 3, "title": "Election news", "body": "Voters are ready."}
    ]
    bm25.build_index(dummy_docs)
    
    results = bm25.search("rice price")
    for r in results:
        print(r['title'])
