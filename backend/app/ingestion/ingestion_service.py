import hashlib
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from app.ingestion.document_parser import document_parser
from app.ingestion.text_chunker import text_chunker
from app.embeddings.embedding_service import embedding_service
from app.vectorstore.vector_store import vector_store
from app.databases.graph_operations import graph_operations
from app.graph.graph_extraction_service import graph_extraction_service


class IngestionService:

    def ingest_document(self, file_path: str, original_filename: str = None):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(file_path)

        filename = original_filename or path.name

        file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        document_id = file_hash

        print(f"\nProcessing: {filename}")
        print("Document ID:", document_id)

        # 1. Extract document text
        text = document_parser.extract(str(path))

        if not text:
            raise ValueError("No extractable text found")

        print("Text extraction completed!")

        # 2. Generate chunks
        chunks = text_chunker.split_text(text)

        if not chunks:
            raise ValueError("No chunks generated")

        print(f"Generated {len(chunks)} chunks!")

        # 3. Generate embeddings
        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedding_service.generate_embeddings(texts)

        print("Embeddings generated!")

        if len(embeddings) != len(chunks):
            raise RuntimeError("Embedding count does not match chunk count")

        # 4. Store document in Neo4j
        graph_operations.store_document(
            document_id=document_id,
            filename=filename
        )

        total_entities = 0
        total_relationships = 0

        # 5. Store chunks, vectors and knowledge graph
        for chunk, embedding in zip(chunks, embeddings):

            chunk_key = (
                f"{document_id}:{chunk['chunk_index']}:{chunk['text']}"
            )

            chunk_id = str(
                uuid5(NAMESPACE_URL, chunk_key)
            )

            graph_operations.store_chunk(
                document_id=document_id,
                chunk_id=chunk_id,
                text=chunk["text"],
                chunk_index=chunk["chunk_index"]
            )

            vector_store.store_vector(
                point_id=chunk_id,
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "chunk_id": chunk_id,
                    "filename": filename,
                    "chunk_index": chunk["chunk_index"],
                    "text": chunk["text"],
                    "start_char": chunk["start_char"],
                    "end_char": chunk["end_char"]
                }
            )

            # 6. Extract and store entities and relationships
            print(
                f"Extracting knowledge graph from chunk "
                f"{chunk['chunk_index'] + 1}/{len(chunks)}..."
            )

            graph_result = graph_extraction_service.process_chunk(
                chunk_id=chunk_id,
                text=chunk["text"],
                document_id=document_id,
                language="auto"
            )

            total_entities += graph_result["entities_stored"]
            total_relationships += graph_result["relationships_stored"]

        print("\nDOCUMENT INGESTION SUCCESSFUL!")

        return {
            "document_id": document_id,
            "filename": filename,
            "total_chunks": len(chunks),
            "total_entities": total_entities,
            "total_relationships": total_relationships,
            "status": "completed"
        }


ingestion_service = IngestionService()

