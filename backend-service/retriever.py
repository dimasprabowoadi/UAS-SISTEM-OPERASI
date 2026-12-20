import json, pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

def build(chunks_path, index_path):
    chunks = json.load(open(chunks_path, encoding='utf-8'))
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vec.fit_transform([c['text'] for c in chunks])
    pickle.dump((vec, matrix, chunks), open(index_path, 'wb'))

class Retriever:
    def __init__(self, index_path, synonyms=None):
        self.vec, self.matrix, self.chunks = pickle.load(open(index_path, 'rb'))
        self.synonyms = synonyms or {}

    def expand(self, q):
        extra = [v for k, v in self.synonyms.items() if k in q.lower()]
        return q + ' ' + ' '.join(extra)

    def search(self, q, k=3):
        scores = linear_kernel(self.vec.transform([self.expand(q)]), self.matrix).ravel()
        top = scores.argsort()[::-1][:k]
        return [dict(self.chunks[i], score=float(scores[i])) for i in top]