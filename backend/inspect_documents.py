from app.databases.neo4j_client import neo4j_client

try:
    with neo4j_client.driver.session() as session:
        records = session.run(
            """
            MATCH (d:Document)
            OPTIONAL MATCH (d)-[:CONTAINS]->(c:Chunk)
            RETURN d.id AS document_id,
                   d.filename AS filename,
                   count(c) AS chunks
            ORDER BY filename
            """
        )

        print("\nEXISTING DOCUMENTS")

        for record in records:
            print(dict(record))

finally:
    neo4j_client.close()
