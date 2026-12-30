from app.vectorstore.vector_store import vector_store

try:
    results = vector_store.client.scroll(
        collection_name="nexus_documents",
        limit=20,
        with_payload=True,
        with_vectors=False
    )[0]

    print("\nEXISTING QDRANT VECTORS")

    for point in results:
        print({
            "id": str(point.id),
            "filename": point.payload.get("filename"),
            "document_id": point.payload.get("document_id"),
            "chunk_id": point.payload.get("chunk_id"),
            "text": point.payload.get("text", "")[:100]
        })

finally:
    vector_store.client.close()
