from thefuzz import process, fuzz

class FuzzyModel:
    def __init__(self):
        self.documents = []
        self.titles = {} # title -> doc_id
        self.id_map = {} # doc_id -> doc

    def build_index(self, documents):
        self.documents = documents
        for doc in documents:
            title = doc.get('title', '')
            if title:
                self.titles[title] = doc['id']
                self.id_map[doc['id']] = doc
                
    def search(self, query, k=5):
        if not self.documents:
            return []
            
        # extractOne or extract list
        # process.extract returns list of (choice, score)
        # We search against titles
        choices = list(self.titles.keys())
        results = process.extract(query, choices, limit=k, scorer=fuzz.token_set_ratio)
        
        final_results = []
        for title, score in results:
            if score > 50: # Threshold
                doc_id = self.titles[title]
                doc = self.id_map[doc_id]
                doc_with_score = doc.copy()
                doc_with_score['fuzzy_score'] = score
                final_results.append(doc_with_score)
                
        return final_results

if __name__ == "__main__":
    fm = FuzzyModel()
    dummy_docs = [{"id": 1, "title": "Election results"}, {"id": 2, "title": "Elections 2024"}]
    fm.build_index(dummy_docs)
    res = fm.search("elction result")
    for r in res:
        print(r['title'], r['fuzzy_score'])
