from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

from app.databases.qdrant_client import qdrant_client


class VectorStore:

    COLLECTION_NAME = "nexus_documents"
    VECTOR_SIZE = 1024

    def __init__(self):
        self.client = qdrant_client.client

    def create_collection(self):
        collections = self.client.get_collections()

        existing_names = [
            collection.name
            for collection in collections.collections
        ]

        if self.COLLECTION_NAME not in existing_names:
            self.client.create_collection(
                collection_name=self.COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=self.VECTOR_SIZE,
                    distance=Distance.COSINE
                )
            )
            print("NEXUS collection created successfully!")
        else:
            print("NEXUS collection already exists!")

    def store_vector(
        self,
        point_id: str,
        vector: list,
        payload: dict
    ):
        if len(vector) != self.VECTOR_SIZE:
            raise ValueError(
                f"Expected {self.VECTOR_SIZE} dimensions, "
                f"received {len(vector)}"
            )

        point = PointStruct(
            id=point_id,
            vector=vector,
            payload=payload
        )

        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=[point],
            wait=True
        )

    def search(
        self,
        query_vector: list,
        limit: int = 5
    ):
        if len(query_vector) != self.VECTOR_SIZE:
            raise ValueError("Invalid query vector dimensions")

        return self.client.query_points(
            collection_name=self.COLLECTION_NAME,
            query=query_vector,
            limit=limit,
            with_payload=True
        ).points


vector_store = VectorStore()
