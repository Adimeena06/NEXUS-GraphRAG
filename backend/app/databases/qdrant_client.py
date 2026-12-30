from qdrant_client import QdrantClient as QdrantSDK
from app.core.config import settings


class QdrantDatabase:
    def __init__(self):
        self.client = QdrantSDK(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            timeout=30
        )

    def verify_connection(self):
        return self.client.get_collections()

    def close(self):
        self.client.close()


qdrant_client = QdrantDatabase()