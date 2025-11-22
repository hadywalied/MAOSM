from typing import List, Optional

from fastapi import APIRouter, File, Form, Request, UploadFile

from maosm.orchestrator.memory.knowledge_ingestor import KnowledgeIngestor

router = APIRouter(
    prefix="/knowledge",
    tags=["Knowledge"],
)

@router.post("/ingest")
async def ingest_documents(
    request: Request,
    files: List[UploadFile] = File(...),
    tags: Optional[str] = Form(None) # Comma-separated tags
):
    """
    Ingest uploaded documents (text/markdown) into the knowledge base.
    """
    # Get the shared QdrantMemory instance from app state
    qdrant_memory = request.app.state.qdrant_memory
    ingestor = KnowledgeIngestor(memory=qdrant_memory)
    results = []

    tag_list = [t.strip() for t in tags.split(",")] if tags else []

    for file in files:
        try:
            content = await file.read()
            text = content.decode("utf-8")

            chunks_count = ingestor.ingest_text(
                text=text,
                source=file.filename,
                tags=tag_list
            )

            results.append({
                "filename": file.filename,
                "status": "success",
                "chunks": chunks_count
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "status": "error",
                "error": str(e)
            })

    return {"results": results}
