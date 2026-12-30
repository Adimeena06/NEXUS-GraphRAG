from app.retrieval.adaptive_retriever import adaptive_retriever
from app.databases.neo4j_client import neo4j_client
from app.vectorstore.vector_store import vector_store

try:
    query = "How does GraphRAG use knowledge graphs to improve retrieval?"

    print("\nQUERY:", query)
    print("\nRUNNING ADAPTIVE RETRIEVAL...\n")

    result = adaptive_retriever.retrieve(
        query=query,
        limit=5,
        candidate_limit=10
    )

    print("\nADAPTIVE RETRIEVAL REPORT")
    print("Strategy:", result["strategy"])
    print("Reason:", result["reason"])
    print("Candidates:", result["candidate_count"])
    print("Final results:", result["total_results"])

    for index, document in enumerate(result["results"], start=1):
        print(f"\nRESULT {index}")
        print("Filename:", document.get("filename"))
        print("Rerank score:", document.get("rerank_score"))
        print("Text:", document.get("text", "")[:400])

    assert result["strategy"] in {"vector", "bm25", "graph", "hybrid"}
    assert result["total_results"] <= 5

    print("\nSUCCESS: ADAPTIVE RETRIEVAL PIPELINE VERIFIED!")

except Exception as error:
    print("\nADAPTIVE RETRIEVAL FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
    vector_store.client.close()
