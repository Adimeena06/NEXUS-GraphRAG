
from app.databases.neo4j_client import neo4j_client

try:
    neo4j_client.verify_connection()
    print("SUCCESS: Connected to Neo4j Aura!")
except Exception as error:
    print("CONNECTION FAILED:")
    print(type(error).__name__, error)
finally:
    neo4j_client.close()
