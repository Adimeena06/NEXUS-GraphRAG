from app.databases.neo4j_client import neo4j_client


class GraphOperations:

    def store_document(self, document_id, filename):
        query = """
        MERGE (d:Document {id: $document_id})
        SET d.filename = $filename,
            d.updated_at = datetime()
        """

        with neo4j_client.driver.session() as session:
            session.run(
                query,
                document_id=document_id,
                filename=filename
            ).consume()

    def store_chunk(self, document_id, chunk_id, text, chunk_index):
        query = """
        MATCH (d:Document {id: $document_id})
        MERGE (c:Chunk {id: $chunk_id})
        SET c.text = $text,
            c.chunk_index = $chunk_index
        MERGE (d)-[:CONTAINS]->(c)
        """

        with neo4j_client.driver.session() as session:
            session.run(
                query,
                document_id=document_id,
                chunk_id=chunk_id,
                text=text,
                chunk_index=chunk_index
            ).consume()

    def create_document_chunk_relationship(self, document_id, chunk_id):
        query = """
        MATCH (d:Document {id: $document_id})
        MATCH (c:Chunk {id: $chunk_id})
        MERGE (d)-[:CONTAINS]->(c)
        """

        with neo4j_client.driver.session() as session:
            session.run(
                query,
                document_id=document_id,
                chunk_id=chunk_id
            ).consume()

    def create_chunk_entity_relationship(self, chunk_id, entity_id):
        query = """
        MATCH (c:Chunk {id: $chunk_id})
        MATCH (e:Entity {id: $entity_id})
        MERGE (c)-[:MENTIONS]->(e)
        """

        with neo4j_client.driver.session() as session:
            session.run(
                query,
                chunk_id=chunk_id,
                entity_id=entity_id
            ).consume()

    def store_entity(self, entity_id, name, entity_type):
        query = """
        MERGE (e:Entity {id: $entity_id})
        SET e.name = $name,
            e.entity_type = $entity_type
        """

        with neo4j_client.driver.session() as session:
            session.run(
                query,
                entity_id=entity_id,
                name=name,
                entity_type=entity_type
            ).consume()

    def store_entity_relationship(
        self,
        source_entity_id,
        target_entity_id,
        relation_type,
        evidence,
        chunk_id
    ):
        query = """
        MATCH (source:Entity {id: $source_entity_id})
        MATCH (target:Entity {id: $target_entity_id})
        MATCH (c:Chunk {id: $chunk_id})

        MERGE (source)-[r:RELATED_TO {
            relation_type: $relation_type,
            evidence: $evidence,
            chunk_id: $chunk_id
        }]->(target)

        RETURN type(r) AS relationship_type
        """

        with neo4j_client.driver.session() as session:
            session.run(
                query,
                source_entity_id=source_entity_id,
                target_entity_id=target_entity_id,
                relation_type=relation_type,
                evidence=evidence,
                chunk_id=chunk_id
            ).consume()


graph_operations = GraphOperations()
