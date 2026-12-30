from app.databases.neo4j_client import neo4j_client


class GraphRetriever:

    def retrieve(self, query: str, limit: int = 5) -> list:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if limit <= 0:
            raise ValueError("Limit must be positive")

        keywords = [
            word.casefold()
            for word in query.split()
            if len(word) > 2
        ]

        cypher_query = """
        MATCH (d:Document)-[:CONTAINS]->(c:Chunk)

        OPTIONAL MATCH (c)-[:MENTIONS]->(e:Entity)

        WITH d, c, collect(DISTINCT e) AS entities

        OPTIONAL MATCH (source:Entity)-[r:RELATED_TO]->(target:Entity)
        WHERE r.chunk_id = c.id
          AND r.document_id = d.id
          AND r.claim_id IS NOT NULL
          AND r.evidence_start_char IS NOT NULL
          AND r.evidence_end_char IS NOT NULL

        WITH d, c, entities,
             collect(DISTINCT CASE
                 WHEN r IS NOT NULL THEN {
                     claim_id: r.claim_id,
                     relation_type: r.relation_type,
                     source_entity: source.name,
                     source_entity_id: source.id,
                     target_entity: target.name,
                     target_entity_id: target.id,
                     evidence: r.evidence,
                     document_id: r.document_id,
                     chunk_id: r.chunk_id,
                     evidence_start_char: r.evidence_start_char,
                     evidence_end_char: r.evidence_end_char,
                     language: r.language,
                     extraction_confidence: r.extraction_confidence
                 }
                 ELSE null
             END) AS raw_relationships

        WITH d, c, entities,
             [item IN raw_relationships WHERE item IS NOT NULL]
             AS relationships

        WITH d, c, entities, relationships,
             any(
                 keyword IN $keywords
                 WHERE toLower(c.text) CONTAINS keyword
             ) AS matched

        WHERE matched OR size(entities) > 0
              OR size(relationships) > 0

        RETURN
            d.id AS document_id,
            d.filename AS filename,
            c.id AS chunk_id,
            c.text AS text,

            [entity IN entities WHERE entity IS NOT NULL |
                {
                    id: entity.id,
                    name: entity.name,
                    entity_type: entity.entity_type
                }
            ] AS entities,

            relationships

        LIMIT $limit
        """

        with neo4j_client.driver.session() as session:
            records = session.run(
                cypher_query,
                keywords=keywords,
                limit=limit
            )

            results = [dict(record) for record in records]

        for result in results:
            result["retrieval_method"] = "graph"

        return results


graph_retriever = GraphRetriever()
