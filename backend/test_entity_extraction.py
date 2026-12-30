from app.graph.entity_extractor import entity_extractor

sample_text = """
Artificial Intelligence combines machine learning
and knowledge representation.

GraphRAG uses knowledge graphs to improve retrieval.
"""

try:
    result = entity_extractor.extract(
        chunk_id="test_chunk",
        text=sample_text
    )

    print("\nEXTRACTED ENTITIES:")

    for entity in result.entities:
        print(
            entity.name,
            "|",
            entity.entity_type,
            "|",
            entity.start_char,
            entity.end_char
        )

    print("\nEXTRACTED RELATIONSHIPS:")

    for relation in result.relationships:
        print(
            relation.source_entity,
            "->",
            relation.relation_type,
            "->",
            relation.target_entity
        )
        print("Evidence:", relation.evidence)

    print("\nSUCCESS: Entity extraction pipeline is working!")

except Exception as error:
    print("EXTRACTION FAILED:")
    print(type(error).__name__, error)
