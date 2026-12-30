from app.retrieval.hybrid_retriever import hybrid_retriever

from app.databases.neo4j_client import neo4j_client
from app.vectorstore.vector_store import vector_store


try:
    query = "knowledge graphs improve retrieval"

    results = hybrid_retriever.retrieve(
        query=query,
        limit=5,
        candidate_limit=10
    )

    print("\nQUERY:", query)
    print("\nHYBRID RETRIEVAL RESULTS:")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Filename:", result["filename"])
        print("RRF Score:", round(result["rrf_score"], 6))
        print("Sources:", result["retrieval_sources"])
        print("Text:", result["text"][:300])

    if results:
        print("\nSUCCESS: Hybrid retrieval is working!")
    else:
        print("\nNo matching results found.")

except Exception as error:
    print("\nHYBRID RETRIEVAL FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
    vector_store.client.close()
