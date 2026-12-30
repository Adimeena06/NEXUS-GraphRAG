import ssl
import certifi

from neo4j import GraphDatabase
from app.core.config import settings


class Neo4jDatabase:
    def __init__(self):
        ssl_context = ssl.create_default_context(
            cafile=certifi.where()
        )

        uri = settings.NEO4J_URI.replace(
            "neo4j+s://",
            "neo4j://",
            1
        )

        self.driver = GraphDatabase.driver(
            uri,
            auth=(
                settings.NEO4J_USERNAME,
                settings.NEO4J_PASSWORD
            ),
            ssl_context=ssl_context
        )

    def verify_connection(self):
        self.driver.verify_connectivity()
        return True

    def close(self):
        self.driver.close()


neo4j_client = Neo4jDatabase()
