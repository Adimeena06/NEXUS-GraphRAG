from app.retrieval.graph_retriever import graph_retriever
from app.databases.neo4j_client import neo4j_client

try:
    query = "knowledge graphs improve retrieval"

    results = graph_retriever.retrieve(
        query=query,
        limit=5
    )

    print("\nQUERY:", query)
    print("\nGRAPH RETRIEVAL RESULTS:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Filename:", result["filename"])
        print("Chunk ID:", result["chunk_id"])
        print("Text:", result["text"][:300])
        print("Entities:", result["entities"])
        print("Relationships:", result["relationships"])

    if results:
        print("\nSUCCESS: Graph retrieval is working!")
    else:
        print("\nNo matching graph results found.")

except Exception as error:
    print("\nGRAPH RETRIEVAL FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
