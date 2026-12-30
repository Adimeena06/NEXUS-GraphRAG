from app.retrieval.bm25_retriever import bm25_retriever
from app.databases.neo4j_client import neo4j_client

try:
    query = "knowledge graphs improve retrieval"

    results = bm25_retriever.retrieve(
        query=query,
        limit=5
    )

    print("\nQUERY:", query)
    print("\nBM25 RESULTS:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Filename:", result["filename"])
        print("Score:", round(result["score"], 4))
        print("Text:", result["text"][:300])

    if results:
        print("\nSUCCESS: BM25 retrieval is working!")
    else:
        print("\nNo matching results found.")

except Exception as error:
    print("BM25 FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
