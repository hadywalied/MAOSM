from qdrant_client import QdrantClient

# print(f"Qdrant Client Version: {qdrant_client.__version__}")

client = QdrantClient(":memory:")
# Create collection
from qdrant_client.models import Distance, VectorParams

client.create_collection("test", vectors_config=VectorParams(size=4, distance=Distance.COSINE))

# Upsert
from qdrant_client import models

client.upsert("test", points=[
    models.PointStruct(id=1, vector=[0.1, 0.1, 0.1, 0.1], payload={"a": 1})
])

# Query
try:
    results = client.query_points("test", query=[0.1, 0.1, 0.1, 0.1], limit=1).points
    print(f"Query results: {results}")
except Exception as e:
    print(f"Query failed: {e}")

