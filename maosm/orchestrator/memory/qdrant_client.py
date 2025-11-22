from qdrant_client import QdrantClient, models

from maosm.orchestrator.config import settings
from maosm.orchestrator.memory.embeddings import get_embedding_service


class QdrantMemory:
    """
    A client for interacting with a local Qdrant instance for semantic memory storage.
    """
    def __init__(self):
        self.client = QdrantClient(path=settings.QDRANT_PATH)
        self.embedding_service = get_embedding_service()
        self.vector_size = 384  # Based on all-MiniLM-L6-v2
        self.collections = {
            "plans": "plan_index",
            "tasks": "task_index",
            "episodic": "episodic_memory_index",
            "knowledge": "knowledge_index",
            "semantic": "semantic_notes_index",
            "tools": "tools_index",
        }

    def get_client(self) -> QdrantClient:
        """Returns the Qdrant client instance."""
        return self.client

    def initialize_collections(self):
        """
        Ensures all necessary collections exist in Qdrant.
        This is safe to run on every startup.
        """
        existing_collections = {col.name for col in self.client.get_collections().collections}
        for collection_name in self.collections.values():
            if collection_name not in existing_collections:
                self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=models.VectorParams(
                        size=self.vector_size,
                        distance=models.Distance.COSINE,
                    ),
                )
                print(f"Created Qdrant collection: {collection_name}")

    def search(self, collection_name: str, query_text: str, limit: int = 5):
        """
        Searches for similar vectors in the specified collection using semantic search.
        
        Args:
            collection_name: Name of the collection to search (e.g., "knowledge", "episodic")
            query_text: The text query to search for
            limit: Maximum number of results to return
            
        Returns:
            List of search results from Qdrant
        """
        # Generate embedding for the query text
        query_vector = self.embedding_service.generate_embedding(query_text)

        # Get the actual collection name from the mapping
        actual_collection_name = self.collections.get(collection_name, collection_name)

        # Search Qdrant
        try:
            results = self.client.query_points(
                collection_name=actual_collection_name,
                query=query_vector,
                limit=limit
            ).points
            return results
        except Exception as e:
            print(f"Search error in collection {actual_collection_name}: {e}")
            return []


if __name__ == "__main__":
    # For debugging and verification
    print("Initializing Qdrant collections...")
    qdrant_memory_instance = QdrantMemory()
    qdrant_memory_instance.initialize_collections()
    print("Qdrant client and collections are ready.")
    print(qdrant_memory_instance.client.get_collections())

