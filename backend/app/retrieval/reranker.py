from sentence_transformers import CrossEncoder


class Reranker:

    MODEL_NAME = "BAAI/bge-reranker-v2-m3"

    def __init__(self):
        print("Loading BGE reranker model...")

        self.model = CrossEncoder(
            self.MODEL_NAME,
            max_length=512,
            device="cpu"
        )

        print("BGE reranker loaded successfully!")

    def rerank(
        self,
        query: str,
        documents: list,
        top_k: int = 5
    ) -> list:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be positive")

        if not documents:
            return []

        pairs = [
            [query, document.get("text", "")]
            for document in documents
        ]

        scores = self.model.predict(pairs)

        ranked_documents = []

        for document, score in zip(documents, scores):
            result = document.copy()
            result["rerank_score"] = float(score)
            ranked_documents.append(result)

        ranked_documents.sort(
            key=lambda item: item["rerank_score"],
            reverse=True
        )

        return ranked_documents[:top_k]


reranker = Reranker()
