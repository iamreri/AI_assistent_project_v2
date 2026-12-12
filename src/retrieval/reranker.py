from sentence_transformers import CrossEncoder


class Reranker:
    """Cross-encoder для переранжирования найденных чанков.

    Берёт пары (query, chunk_text) и выдаёт скор релевантности в диапазоне
    примерно [-11, +11]. Чем выше — тем лучше. Порог ставится по этому скору,
    он даёт широкий разброс (в отличие от embedding cosine similarity E5).
    """

    def __init__(self, model_name="BAAI/bge-reranker-v2-m3"):
        print(f"Загрузка reranker: {model_name}")
        self.model = CrossEncoder(model_name)
        print("Reranker готов.")

    def rerank(self, query: str, chunks: list[dict], top_n: int = 6) -> list[dict]:
        if not chunks:
            return []
        pairs = [(query, c["text"]) for c in chunks]
        scores = self.model.predict(pairs)
        for chunk, score in zip(chunks, scores):
            chunk["rerank_score"] = float(score)
        ranked = sorted(chunks, key=lambda c: c["rerank_score"], reverse=True)
        return ranked[:top_n]
