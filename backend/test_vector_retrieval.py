from app.retrieval.vector_retriever import vector_retriever

try:
    query = "What is Artificial Intelligence?"

    results = vector_retriever.retrieve(
        query=query,
        limit=5
    )

    print("\nQUERY:", query)
    print("\nRETRIEVED RESULTS:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Filename:", result["filename"])
        print("Score:", round(result["score"], 4))
        print("Text:", result["text"][:300])

    print("\nSUCCESS: Vector retrieval is working!")

except Exception as error:
    print("RETRIEVAL FAILED:")
    print(type(error).__name__, error)

finally:
    vector_retriever
    from app.databases.neo4j_client import neo4j_client
    neo4j_client.close()
    from app.vectorstore.vector_store import vector_store
    vector_store.client.close()
