import hashlib

from app.graph.entity_extractor import entity_extractor
from app.databases.graph_operations import graph_operations


class GraphExtractionService:

    def process_chunk(
        self,
        chunk_id: str,
        text: str,
        document_id: str = None,
        language: str = "auto"
    ) -> dict:

        if not chunk_id or not text.strip():
            raise ValueError("Chunk ID and text are required")

        if not document_id:
            raise ValueError("Document ID is required")

        result = entity_extractor.extract(
            chunk_id=chunk_id,
            text=text,
            language=language
        )

        entity_ids = {}

        for entity in result.entities:

            normalized_name = entity.name.casefold()
            entity_key = f"{entity.entity_type}:{normalized_name}"

            entity_id = hashlib.sha256(
                entity_key.encode("utf-8")
            ).hexdigest()

            entity_ids[normalized_name] = entity_id

            graph_operations.store_entity(
                entity_id=entity_id,
                name=entity.name,
                entity_type=entity.entity_type
            )

            graph_operations.create_chunk_entity_relationship(
                chunk_id=chunk_id,
                entity_id=entity_id
            )

        stored_relationships = 0

        for relation in result.relationships:

            source_id = entity_ids.get(
                relation.source_entity.casefold()
            )

            target_id = entity_ids.get(
                relation.target_entity.casefold()
            )

            if not source_id or not target_id:
                continue

            graph_operations.store_entity_relationship(
                source_entity_id=source_id,
                target_entity_id=target_id,
                relation_type=relation.relation_type,
                evidence=relation.evidence,
                chunk_id=chunk_id,
                document_id=document_id,
                evidence_start_char=relation.evidence_start_char,
                evidence_end_char=relation.evidence_end_char,
                language=result.language,
                extraction_confidence=relation.extraction_confidence
            )

            stored_relationships += 1

        return {
            "chunk_id": chunk_id,
            "entities_stored": len(entity_ids),
            "relationships_stored": stored_relationships,
            "language": result.language,
            "status": "completed"
        }


graph_extraction_service = GraphExtractionService()
