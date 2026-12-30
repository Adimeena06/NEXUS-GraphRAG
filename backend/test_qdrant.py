from app.databases.qdrant_client import qdrant_client

try:
    result = qdrant_client.verify_connection()

    print("SUCCESS: Connected to Qdrant Cloud!")
    print("Existing collections:", result.collections)

except Exception as error:
    print("CONNECTION FAILED:")
    print(type(error).__name__, error)

finally:
    qdrant_client.close()