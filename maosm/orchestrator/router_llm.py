import httpx
from fastapi import APIRouter

from .config import settings

router = APIRouter(
    prefix="/llm",
    tags=["LLM"],
)

@router.post("/chat/completions")
async def proxy_chat_completions(request: dict):
    """
    Proxy endpoint for LM Studio's chat completions API.
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.LM_STUDIO_API_URL}/chat/completions",
                json=request,
                timeout=120, # Allow for longer model responses
            )
            response.raise_for_status()
            return response.json()
        except httpx.RequestError as e:
            return {"error": f"Failed to connect to LM Studio: {e}"}
        except httpx.HTTPStatusError as e:
            return {"error": f"LM Studio returned an error: {e.response.text}"}

@router.post("/embeddings")
async def proxy_embeddings(request: dict):
    """
    Proxy endpoint for LM Studio's embeddings API.
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.LM_STUDIO_API_URL}/embeddings",
                json=request,
                timeout=30,
            )
            response.raise_for_status()
            return response.json()
        except httpx.RequestError as e:
            return {"error": f"Failed to connect to LM Studio: {e}"}
        except httpx.HTTPStatusError as e:
            return {"error": f"LM Studio returned an error: {e.response.text}"}
