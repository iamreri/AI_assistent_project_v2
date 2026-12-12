from sentence_transformers import SentenceTransformer

class Embedder:
    def __init__(self, model_name="intfloat/multilingual-e5-small"):
        self.model = SentenceTransformer(model_name)

    def encode_query(self, texts: list[str]):
        """Для запросов пользователя — обязательный префикс 'query: '."""
        prefixed = [f"query: {t}" for t in texts]
        return self.model.encode(prefixed, normalize_embeddings=True).tolist()

    def encode_passages(self, texts: list[str]):
        """Для документов при индексации — обязательный префикс 'passage: '."""
        prefixed = [f"passage: {t}" for t in texts]
        return self.model.encode(prefixed, normalize_embeddings=True).tolist()