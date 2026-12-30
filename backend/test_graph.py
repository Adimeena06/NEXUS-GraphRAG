from app.databases.neo4j_client import neo4j_client
from app.databases.graph_operations import graph_operations


def test_graph():
    with neo4j_client.driver.session() as session:

        # Create sample document
        session.run("""
            MERGE (d:Document {id: 'test_doc_001'})
            SET d.name = 'NEXUS Test Document'
        """).consume()

        # Create sample chunk
        session.run("""
            MERGE (c:Chunk {id: 'test_chunk_001'})
            SET c.text = 'Artificial Intelligence and Machine Learning'
        """).consume()

        # Create sample entity
        session.run("""
            MERGE (e:Entity {id: 'test_entity_001'})
            SET e.name = 'Artificial Intelligence'
        """).consume()

    # Create graph relationships
    graph_operations.create_document_chunk_relationship(
        'test_doc_001',
        'test_chunk_001'
    )

    graph_operations.create_chunk_entity_relationship(
        'test_chunk_001',
        'test_entity_001'
    )

    # Verify relationships
    with neo4j_client.driver.session() as session:
        result = session.run("""
            MATCH (d:Document)-[:CONTAINS]->(c:Chunk)
                  -[:MENTIONS]->(e:Entity)
            WHERE d.id = 'test_doc_001'
            RETURN d.name AS document,
                   c.id AS chunk,
                   e.name AS entity
        """)

        records = list(result)

        for record in records:
            print("Document:", record["document"])
            print("Chunk:", record["chunk"])
            print("Entity:", record["entity"])

        assert len(records) == 1, "Graph relationship test failed!"

    print("\nSUCCESS: NEXUS graph relationships are working!")


if __name__ == "__main__":
    try:
        test_graph()
    except Exception as error:
        print("TEST FAILED:")
        print(type(error).__name__, error)
    finally:
        neo4j_client.close()
