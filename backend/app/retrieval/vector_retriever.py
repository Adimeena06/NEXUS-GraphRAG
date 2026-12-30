from app.embeddings.embedding_service import embedding_service
from app.vectorstore.vector_store import vector_store


class VectorRetriever:

    def retrieve(self, query: str, limit: int = 5) -> list:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        # Convert user query into an embedding
        query_vector = embedding_service.generate_embedding(query)

        # Search Qdrant
        results = vector_store.search(
            query_vector=query_vector,
            limit=limit
        )

        # Format results
        retrieved_chunks = []

        for result in results:
            retrieved_chunks.append({
                "chunk_id": result.payload.get("chunk_id"),
                "document_id": result.payload.get("document_id"),
                "filename": result.payload.get("filename"),
                "text": result.payload.get("text"),
                "score": result.score,
                "retrieval_method": "vector"
            })

        return retrieved_chunks


vector_retriever = VectorRetriever()
