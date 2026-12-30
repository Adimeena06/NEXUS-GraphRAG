from app.vectorstore.vector_store import vector_store

OLD_VECTOR_IDS = [
    "1cc927e9-8742-4ccc-8171-ce41ca14f537",
    "211a2460-70b1-4bff-96dd-810c5f278a85"
]

try:
    vector_store.client.delete(
        collection_name="nexus_documents",
        points_selector=OLD_VECTOR_IDS,
        wait=True
    )

    print("SUCCESS: Two old test vectors deleted!")

    remaining = vector_store.client.count(
        collection_name="nexus_documents",
        exact=True
    )

    print("Remaining Qdrant vectors:", remaining.count)

finally:
    vector_store.client.close()
