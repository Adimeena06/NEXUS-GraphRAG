from uuid import uuid4

from app.embeddings.embedding_service import embedding_service
from app.vectorstore.vector_store import vector_store


def test_vector_search():

    text = (
        "Artificial Intelligence combines machine learning "
        "and knowledge representation."
    )

    # Generate embedding
    vector = embedding_service.generate_embedding(text)

    # Store in Qdrant
    point_id = str(uuid4())

    vector_store.store_vector(
        point_id=point_id,
        vector=vector,
        payload={
            "document_id": "test_doc_001",
            "chunk_id": "test_chunk_001",
            "text": text,
            "language": "english"
        }
    )

    print("Vector stored successfully!")

    # Search using a similar query
    query = "What is Artificial Intelligence?"
    query_vector = embedding_service.generate_embedding(query)

    results = vector_store.search(
        query_vector=query_vector,
        limit=3
    )

    print("\nSearch results:")

    for result in results:
        print("Score:", round(result.score, 4))
        print("Text:", result.payload["text"])

    assert any(
        result.id == point_id for result in results
    ), "Stored vector was not retrieved!"

    print("\nSUCCESS: Qdrant vector search is working!")


if __name__ == "__main__":
    try:
        test_vector_search()
    except Exception as error:
        print("TEST FAILED:")
        print(type(error).__name__, error)
    finally:
        vector_store.client.close()
