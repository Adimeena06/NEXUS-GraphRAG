from app.databases.neo4j_client import neo4j_client


class GraphRetriever:

    def retrieve(self, query: str, limit: int = 5) -> list:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if limit <= 0:
            raise ValueError("Limit must be positive")

        # Extract keywords from the query
        keywords = [
            word.lower()
            for word in query.split()
            if len(word) > 2
        ]

        cypher_query = """
        MATCH (d:Document)-[:CONTAINS]->(c:Chunk)

        OPTIONAL MATCH (c)-[:MENTIONS]->(e:Entity)
        OPTIONAL MATCH (e)-[r:RELATED_TO]->(related)

        WITH d, c,
             collect(DISTINCT e) AS entities,
             collect(DISTINCT {
                 relationship: type(r),
                 target: related.name,
                 target_id: related.id
             }) AS relationships

        WITH d, c, entities, relationships,
             any(
                 keyword IN $keywords
                 WHERE toLower(c.text) CONTAINS keyword
             ) AS matched

        WHERE matched OR size(entities) > 0

        RETURN
            d.id AS document_id,
            d.filename AS filename,
            c.id AS chunk_id,
            c.text AS text,
            [entity IN entities |
                {id: entity.id, name: entity.name}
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
