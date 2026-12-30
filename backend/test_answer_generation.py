from app.retrieval.adaptive_retriever import adaptive_retriever
from app.llm.answer_generator import answer_generator
from app.databases.neo4j_client import neo4j_client
from app.vectorstore.vector_store import vector_store

try:
    query = "How does GraphRAG use knowledge graphs to improve retrieval?"

    print("\n1. RUNNING ADAPTIVE RETRIEVAL...")

    retrieval_report = adaptive_retriever.retrieve(
        query=query,
        limit=5,
        candidate_limit=10
    )

    print("\n2. GENERATING GROUNDED ANSWER...")

    response = answer_generator.generate(
        query=query,
        retrieval_report=retrieval_report
    )

    print("\n========== NEXUS GRAPHRAG ANSWER ==========")
    print(response["answer"])

    print("\n========== RETRIEVAL STRATEGY ==========")
    print(response["strategy"])

    print("\n========== SOURCE CITATIONS ==========")

    for citation in response["citations"]:
        print(
            f"[{citation['citation_id']}] "
            f"{citation['filename']} | "
            f"Chunk: {citation['chunk_id']}"
        )

    assert response["answer"]
    assert response["citations"]

    print("\nSUCCESS: RETRIEVAL-TO-ANSWER PIPELINE VERIFIED!")

except Exception as error:
    print("\nPIPELINE FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
    vector_store.client.close()
