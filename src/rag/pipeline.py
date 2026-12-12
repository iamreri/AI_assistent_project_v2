from src.embeddings.encoder import Embedder
from src.retrieval.vector_store import VectorStore
from src.retrieval.reranker import Reranker
from src.generation.llm import LLMGenerator


class RAGPipeline:
    def __init__(self):
        print("Инициализация компонентов...")
        self.embedder = Embedder()
        self.vector_store = VectorStore()
        self.reranker = Reranker()
        self.llm = LLMGenerator()

    def index_data(self, chunks_path="data/chunks/chunks_semantic.jsonl"):
        self.vector_store.index_data(chunks_path, self.embedder)

    def ask(self, query: str, top_k: int = 6, fetch_k: int = 20, min_rerank_score: float = -999.0):
        # 1. Эмбеддинг вопроса (с префиксом "query: ")
        query_emb = self.embedder.encode_query([query])[0]

        # 2. Широкий поиск в базе (берём больше кандидатов)
        candidates = self.vector_store.search(query_emb, top_k=fetch_k)

        # 3. Переранжирование cross-encoder'ом
        if not candidates:
            return {
                "answer": "В базе знаний нет ответа на этот вопрос. "
                          "Рекомендую обратиться в учебный отдел или деканат.",
                "chunks": [],
            }

        chunks = self.reranker.rerank(query, candidates, top_n=top_k)

        # 4. Проверка релевантности по reranker-скору
        if not chunks or chunks[0].get("rerank_score", -999) < min_rerank_score:
            return {
                "answer": "В базе знаний нет ответа на этот вопрос. "
                          "Рекомендую обратиться в учебный отдел или деканат.",
                "chunks": [],
            }

        # 5. Генерация ответа
        answer = self.llm.generate(query, chunks)
        return {"answer": answer, "chunks": chunks}
