from app.graph.graph_extraction_service import graph_extraction_service
from app.databases.graph_operations import graph_operations
from app.databases.neo4j_client import neo4j_client


document_id = "nexus_graph_extraction_test_doc"
chunk_id = "test_chunk_001"

sample_text = """
Artificial Intelligence combines machine learning
and knowledge representation.

GraphRAG uses knowledge graphs to improve retrieval.
"""

try:
    # Create the source document and chunk first
    graph_operations.store_document(
        document_id=document_id,
        filename="graph_extraction_test.txt"
    )

    graph_operations.store_chunk(
        document_id=document_id,
        chunk_id=chunk_id,
        text=sample_text,
        chunk_index=0
    )

    # Run Gemini extraction and Neo4j storage
    result = graph_extraction_service.process_chunk(
        chunk_id=chunk_id,
        text=sample_text
    )

    print("\nGRAPH EXTRACTION RESULT:")
    print(result)

    with neo4j_client.driver.session() as session:

        records = session.run(
            """
            MATCH (c:Chunk {id: $chunk_id})-[:MENTIONS]->(e:Entity)
            RETURN e.name AS name,
                   e.entity_type AS entity_type
            ORDER BY name
            """,
            chunk_id=chunk_id
        )

        entities = list(records)

        print("\nENTITIES STORED IN NEO4J:")

        for record in entities:
            print(record["name"], "|", record["entity_type"])

        relationships = session.run(
            """
            MATCH (source:Entity)-[r:RELATED_TO]->(target:Entity)
            WHERE r.chunk_id = $chunk_id
            RETURN source.name AS source,
                   r.relation_type AS relation,
                   target.name AS target,
                   r.evidence AS evidence
            """,
            chunk_id=chunk_id
        )

        print("\nRELATIONSHIPS STORED IN NEO4J:")

        for record in relationships:
            print(
                record["source"],
                "->",
                record["relation"],
                "->",
                record["target"]
            )
            print("Evidence:", record["evidence"])

        if not entities:
            raise RuntimeError("No entities were connected to the chunk")

        print("\nSUCCESS: Gemini-to-Neo4j integration verified!")

except Exception as error:
    print("\nINTEGRATION TEST FAILED:")
    print(type(error).__name__, error)

finally:
    neo4j_client.close()
