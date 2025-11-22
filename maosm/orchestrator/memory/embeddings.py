"""
Embedding service for generating vector embeddings from text.
Uses sentence-transformers with a local model.
"""
from typing import Optional

from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """
    Service for generating embeddings using sentence-transformers.
    Lazy-loads the model on first use to avoid startup delays.
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize the embedding service.
        
        Args:
            model_name: Name of the sentence-transformers model to use.
                       Default is all-MiniLM-L6-v2 (384 dimensions, fast, good quality)
        """
        self.model_name = model_name
        self.vector_size = 384  # Standard size for MiniLM and nomic-embed-text
        self._model: Optional[SentenceTransformer] = None

    def _load_model(self):
        """Lazy-load the model on first use."""
        if self._model is None:
            print(f"Loading embedding model: {self.model_name}...")
            self._model = SentenceTransformer(self.model_name)
            print(f"Model loaded successfully. Vector size: {self.vector_size}")

    def generate_embedding(self, text: str) -> list[float]:
        """
        Generate an embedding vector for the given text.
        
        Args:
            text: The text to embed
            
        Returns:
            A list of floats representing the embedding vector
        """
        self._load_model()

        # Generate embedding
        embedding = self._model.encode(text, convert_to_numpy=True)

        # Convert to list and return
        return embedding.tolist()

    def generate_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple texts in a batch (more efficient).
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        self._load_model()

        # Generate embeddings in batch
        embeddings = self._model.encode(texts, convert_to_numpy=True)

        # Convert to list of lists
        return embeddings.tolist()


# Global singleton instance
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    """
    Get the global embedding service instance.
    Creates it on first call (singleton pattern).
    """
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service


if __name__ == "__main__":
    # Test the embedding service
    service = EmbeddingService()

    # Test single embedding
    text = "This is a test sentence for embedding generation."
    embedding = service.generate_embedding(text)
    print(f"Generated embedding with {len(embedding)} dimensions")
    print(f"First 5 values: {embedding[:5]}")

    # Test batch embeddings
    texts = [
        "First test sentence",
        "Second test sentence",
        "Third test sentence"
    ]
    embeddings = service.generate_embeddings_batch(texts)
    print(f"\nGenerated {len(embeddings)} embeddings in batch")
    print(f"Each embedding has {len(embeddings[0])} dimensions")
