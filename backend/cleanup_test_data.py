from app.databases.neo4j_client import neo4j_client
from app.vectorstore.vector_store import vector_store

KEEP_DOCUMENT_ID = (
    "61a91905c12e1c65c3a858906b9659c32c3593b44ded11c7d83350b4bf5dc511"
)

try:
    # Find old document and chunk IDs
    with neo4j_client.driver.session() as session:
        records = session.run(
            """
            MATCH (d:Document)
            WHERE d.id <> $keep_id
            OPTIONAL MATCH (d)-[:CONTAINS]->(c:Chunk)
            RETURN d.id AS document_id,
                   collect(c.id) AS chunk_ids
            """,
            keep_id=KEEP_DOCUMENT_ID
        ).single()

        old_document_id = records["document_id"]
        old_chunk_ids = records["chunk_ids"]

        print("Old chunks identified:", len(old_chunk_ids))

        # Delete only the old documents and their chunks
        session.run(
            """
            MATCH (d:Document)
            WHERE d.id <> $keep_id
            OPTIONAL MATCH (d)-[:CONTAINS]->(c:Chunk)
            DETACH DELETE d, c
            """,
            keep_id=KEEP_DOCUMENT_ID
        ).consume()

    # Remove corresponding vectors from Qdrant
    if old_chunk_ids:
        vector_store.client.delete(
            collection_name="nexus_documents",
            points_selector=old_chunk_ids,
            wait=True
        )

    print("\nOld test records cleaned successfully!")

finally:
    neo4j_client.close()
    vector_store.client.close()
