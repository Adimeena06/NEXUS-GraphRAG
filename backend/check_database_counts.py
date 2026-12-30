from app.databases.neo4j_client import neo4j_client
from app.vectorstore.vector_store import vector_store

try:
    with neo4j_client.driver.session() as session:
        documents = session.run(
            "MATCH (d:Document) RETURN count(d) AS total"
        ).single()["total"]

        chunks = session.run(
            "MATCH (c:Chunk) RETURN count(c) AS total"
        ).single()["total"]

    vectors = vector_store.client.count(
        collection_name="nexus_documents",
        exact=True
    ).count

    print("\nDATABASE COUNTS")
    print("Neo4j Documents:", documents)
    print("Neo4j Chunks:", chunks)
    print("Qdrant Vectors:", vectors)

finally:
    neo4j_client.close()
    vector_store.client.close()
