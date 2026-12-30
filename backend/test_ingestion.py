from app.ingestion.ingestion_service import ingestion_service
from app.databases.neo4j_client import neo4j_client
from app.vectorstore.vector_store import vector_store


try:
    result = ingestion_service.ingest_document(
        "sample_documents/test_document.pdf"
    )

    print("\nINGESTION RESULT:")
    print(result)

    # Verify Neo4j document and chunk records
    with neo4j_client.driver.session() as session:
        graph_result = session.run("""
            MATCH (d:Document)-[:CONTAINS]->(c:Chunk)
            WHERE d.id = $document_id
            RETURN d.filename AS filename,
                   count(c) AS total_chunks
        """, document_id=result["document_id"])

        record = graph_result.single()

        print("\nNEO4J VERIFICATION:")
        print("Filename:", record["filename"])
        print("Chunks:", record["total_chunks"])

    # Verify Qdrant vector records
    qdrant_result = vector_store.client.count(
        collection_name=vector_store.COLLECTION_NAME,
        count_filter=None,
        exact=True
    )

    print("\nQDRANT VERIFICATION:")
    print("Stored vectors:", qdrant_result.count)

    assert record["total_chunks"] == result["total_chunks"]
    assert qdrant_result.count >= result["total_chunks"]

    print("\nSUCCESS: DOCUMENT INGESTED INTO BOTH DATABASES!")

except Exception as error:
    print("\nINGESTION TEST FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
    vector_store.client.close()
