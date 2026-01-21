import json
import re
from collections import defaultdict
import glob
import os

class InvertedIndex:
    def __init__(self):
        self.index = defaultdict(list)
        self.doc_map = {} # ID -> Title/Metadata
        
    def tokenize(self, text):
        # Basic tokenization: split by whitespace, remove punctuation
        # This is language agnostic for now, effectively "whitespace tokenizer"
        # For Bangla, we might need better normalization later
        text = str(text).lower()
        # Remove common punctuation (Bangla and English)
        text = re.sub(r'[^\w\s\u0980-\u09FF]', '', text) 
        return text.split()

    def build_index(self, documents):
        """
        documents: list of dicts with 'id', 'body', 'title'
        """
        for doc in documents:
            doc_id = doc['id']
            self.doc_map[doc_id] = {
                'title': doc.get('title', ''),
                'url': doc.get('url', ''),
                'lang': doc.get('language', '')
            }
            
            # Indexing both title and body
            content = f"{doc.get('title', '')} {doc.get('body', '')}"
            tokens = self.tokenize(content)
            
            # Create a set of unique tokens for this document (boolean retrieval style initially)
            # or keep all for frequency (BM25 needs frequency). 
            # For "Simple Inverted Index" step, we often just need list of DocIDs.
            # But let's store term frequency: {term: {doc_id: freq, ...}}
            # Or simpler: {term: [doc_id, doc_id...]}
            
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.index[token].append(doc_id)
                
        print(f"Index built with {len(self.index)} terms from {len(documents)} documents.")

    def search(self, query):
        tokens = self.tokenize(query)
        if not tokens:
            return []
        
        # Simple boolean AND
        result_sets = [set(self.index[t]) for t in tokens if t in self.index]
        if not result_sets:
            return []
            
        common_docs = set.intersection(*result_sets)
        
        results = []
        for doc_id in common_docs:
            results.append(self.doc_map[doc_id])
            
        return results

    def save(self, filepath="index.json"):
        # Not saving defaultdict content easily to JSON as is, convert to dict
        data = {
            "index": dict(self.index),
            "doc_map": self.doc_map
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
            
    def load(self, filepath="index.json"):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.index = defaultdict(list, data['index'])
            self.doc_map = data['doc_map']

if __name__ == "__main__":
    # Test with dummy data or load real if exists
    idx = InvertedIndex()
    
    docs = []
    # Try to load clean data if available
    for fpath in ["clean_english.json", "clean_bangla.json"]:
        if os.path.exists(fpath):
            with open(fpath, 'r', encoding='utf-8') as f:
                docs.extend(json.load(f))
                
    if docs:
        idx.build_index(docs)
        
        # Test Search
        q = "election"
        print(f"Searching for '{q}'...")
        res = idx.search(q)
        print(f"Found {len(res)} results.")
        for r in res[:3]:
            print(f"- {r['title']}")
            
        q_bn = "নির্বাচন" # Election in Bangla
        print(f"Searching for '{q_bn}'...")
        res = idx.search(q_bn)
        print(f"Found {len(res)} results.")
        for r in res[:3]:
            print(f"- {r['title']}")
    else:
        print("No data found to index. Run scrapers and cleaner first.")
