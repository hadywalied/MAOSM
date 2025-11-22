"""
Router for memory search operations.
Allows searching across knowledge, episodic, and semantic memory collections.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from maosm.orchestrator.memory.qdrant_client import QdrantMemory

router = APIRouter(prefix="/memory", tags=["memory"])

def get_qdrant_memory(request: Request) -> QdrantMemory:
    """Dependency to get Qdrant memory instance from app state."""
    return request.app.state.qdrant_memory

class MemorySearchRequest(BaseModel):
    query: str
    collection: Optional[str] = None  # If None, search all collections
    limit: int = 10

class MemorySearchResult(BaseModel):
    collection: str
    content: str
    score: float
    metadata: dict

class MemorySearchResponse(BaseModel):
    results: List[MemorySearchResult]
    total: int

@router.post("/search", response_model=MemorySearchResponse)
async def search_memory(
    request: MemorySearchRequest,
    memory: QdrantMemory = Depends(get_qdrant_memory)
):
    """
    Search across memory collections using semantic search.
    
    Args:
        request: Search query, optional collection filter, and result limit
        memory: Qdrant memory instance
        
    Returns:
        List of search results with content, scores, and metadata
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # Define collections to search
    collections_to_search = []
    if request.collection:
        collections_to_search = [request.collection]
    else:
        # Search all available collections
        collections_to_search = ["knowledge", "episodic_memory_index", "semantic_notes_index", "plan_index"]

    all_results = []

    # Search each collection
    for collection_name in collections_to_search:
        try:
            results = memory.search(
                collection_name=collection_name,
                query_text=request.query,
                limit=request.limit
            )

            # Convert to response format
            for result in results:
                # Extract relevant content based on collection type
                content = ""
                metadata = result.payload or {}

                if collection_name == "knowledge":
                    content = metadata.get("content", "")
                elif collection_name == "episodic_memory_index":
                    content = f"{metadata.get('summary', '')} | Outcome: {metadata.get('outcome', '')}"
                elif collection_name == "semantic_notes_index":
                    content = metadata.get("summary", "")
                elif collection_name == "plan_index":
                    content = f"Goal: {metadata.get('goal', '')} | {metadata.get('assumptions', '')}"

                all_results.append(
                    MemorySearchResult(
                        collection=collection_name,
                        content=content,
                        score=result.score,
                        metadata=metadata
                    )
                )
        except Exception as e:
            # Log error but continue searching other collections
            print(f"Error searching collection {collection_name}: {e}")
            continue

    # Sort by score (highest first)
    all_results.sort(key=lambda x: x.score, reverse=True)

    # Limit total results
    all_results = all_results[:request.limit * len(collections_to_search)]

    return MemorySearchResponse(
        results=all_results,
        total=len(all_results)
    )

@router.get("/collections")
async def list_collections(memory: QdrantMemory = Depends(get_qdrant_memory)):
    """
    List all available memory collections.
    """
    collections = ["knowledge", "episodic_memory_index", "semantic_notes_index", "plan_index"]
    return {"collections": collections}
