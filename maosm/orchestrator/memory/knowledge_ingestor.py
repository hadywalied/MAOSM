import uuid
from datetime import UTC, datetime
from typing import List

from qdrant_client import models

from maosm.orchestrator.memory.qdrant_client import QdrantMemory


class KnowledgeIngestor:
    """
    Handles ingestion of text documents into the knowledge memory.
    Performs chunking and embedding.
    """

    def __init__(self, memory: QdrantMemory):
        """
        Args:
            memory: An existing QdrantMemory instance (to avoid DB locking issues).
        """
        self.memory = memory
        self.embedding_service = self.memory.embedding_service

    def ingest_text(self, text: str, source: str, tags: List[str] = []) -> int:
        """
        Ingests a text document.
        Returns the number of chunks created.
        """
        chunks = self._chunk_text(text)
        points = []

        print(f"Ingesting {len(chunks)} chunks from {source}...")

        for i, chunk in enumerate(chunks):
            # Generate embedding
            vector = self.embedding_service.generate_embedding(chunk)

            # Create payload
            payload = {
                "content": chunk,
                "source": source,
                "tags": tags,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "created_at": datetime.now(UTC).isoformat()
            }

            # Create point
            point = models.PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload=payload
            )
            points.append(point)

        # Store in Qdrant
        if points:
            self.memory.client.upsert(
                collection_name=self.memory.collections["knowledge"],
                points=points
            )

        return len(points)

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Splits text into overlapping chunks.
        Simple character-based chunking for now.
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)

            # Move start forward, subtracting overlap
            start += (chunk_size - overlap)

        return chunks
