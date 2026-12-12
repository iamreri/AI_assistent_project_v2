import json
from rank_bm25 import BM25Okapi

class BM25Retriever:
    def __init__(self, chunks_path="data/chunks/chunks_semantic.jsonl"):
        self.chunks = []
        with open(chunks_path, "r", encoding="utf-8") as f:
            for line in f:
                self.chunks.append(json.loads(line))
        
        tokenized_corpus = []
        for c in self.chunks:
            text = c["text"].lower()
            tokens = [word.strip(".,!?()[]{}:;\"'«»—") for word in text.split()]
            tokenized_corpus.append([t for t in tokens if t])
        
        self.bm25 = BM25Okapi(tokenized_corpus)

    def search(self, query: str, top_k: int = 20):
        tokenized_query = [word.strip(".,!?()[]{}:;\"'«»—") for word in query.lower().split()]
        tokenized_query = [t for t in tokenized_query if t]
        
        scores = self.bm25.get_scores(tokenized_query)
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                chunk = self.chunks[idx]
                results.append({
                    "text": chunk["text"],
                    "metadata": chunk.get("metadata", {}),
                    "score": float(scores[idx])
                })
        return results
