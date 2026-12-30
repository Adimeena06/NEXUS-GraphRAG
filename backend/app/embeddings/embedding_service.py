from sentence_transformers import SentenceTransformer


class EmbeddingService:

    MODEL_NAME = "BAAI/bge-m3"
    EMBEDDING_DIMENSION = 1024

    def __init__(self):
        print("Loading BGE-M3 model...")
        self.model = SentenceTransformer(
            self.MODEL_NAME,
            device="cpu"
        )
        print("BGE-M3 loaded successfully!")

    def generate_embedding(self, text: str) -> list:
        if not text.strip():
            raise ValueError("Text cannot be empty")

        embedding = self.model.encode(
            text,
            normalize_embeddings=True
        )

        return embedding.tolist()

    def generate_embeddings(self, texts: list) -> list:
        if not texts:
            return []

        return self.model.encode(
            texts,
            normalize_embeddings=True,
            batch_size=4,
            show_progress_bar=True
        ).tolist()


embedding_service = EmbeddingService()
