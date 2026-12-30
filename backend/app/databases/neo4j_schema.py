from app.databases.neo4j_client import neo4j_client


SCHEMA_QUERIES = [
    # Unique IDs for each node type
    "CREATE CONSTRAINT document_id_unique IF NOT EXISTS FOR (n:Document) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT chunk_id_unique IF NOT EXISTS FOR (n:Chunk) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (n:Entity) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT concept_id_unique IF NOT EXISTS FOR (n:Concept) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT topic_id_unique IF NOT EXISTS FOR (n:Topic) REQUIRE n.id IS UNIQUE",

    # Indexes for faster name-based searches
    "CREATE INDEX entity_name_index IF NOT EXISTS FOR (n:Entity) ON (n.name)",
    "CREATE INDEX concept_name_index IF NOT EXISTS FOR (n:Concept) ON (n.name)",
    "CREATE INDEX topic_name_index IF NOT EXISTS FOR (n:Topic) ON (n.name)",
]


def initialize_schema():
    with neo4j_client.driver.session() as session:
        for query in SCHEMA_QUERIES:
            session.run(query).consume()

    print("SUCCESS: NEXUS GraphRAG schema initialized!")

    print("\nCreated constraints:")
    print("- Document.id")
    print("- Chunk.id")
    print("- Entity.id")
    print("- Concept.id")
    print("- Topic.id")

    print("\nCreated indexes:")
    print("- Entity.name")
    print("- Concept.name")
    print("- Topic.name")


if __name__ == "__main__":
    try:
        initialize_schema()
    except Exception as error:
        print("SCHEMA INITIALIZATION FAILED:")
        print(type(error).__name__, error)
    finally:
        neo4j_client.close()
