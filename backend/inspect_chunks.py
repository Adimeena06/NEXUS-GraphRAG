from app.databases.neo4j_client import neo4j_client

try:
    with neo4j_client.driver.session() as session:
        records = session.run(
            """
            MATCH (c:Chunk)
            RETURN c.id AS id,
                   c.text AS text
            """
        )

        print("\nSTORED CHUNKS:")

        for record in records:
            print("\nChunk ID:", record["id"])
            print("Text:", repr(record["text"]))

finally:
    neo4j_client.close()
