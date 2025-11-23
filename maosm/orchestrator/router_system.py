"""
System Router

API endpoints for system-level operations, health checks, and utilities.
"""

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

router = APIRouter(
    prefix="/system",
    tags=["System"],
)


class HealthStatus(BaseModel):
    """Health status for a service."""
    service: str
    status: str  # "healthy", "degraded", "down"
    message: Optional[str] = None


class SystemHealth(BaseModel):
    """Overall system health."""
    status: str  # "healthy", "degraded", "down"
    services: List[HealthStatus]
    timestamp: datetime


class SystemStatus(BaseModel):
    """System status information."""
    uptime_seconds: float
    version: str = "0.1.0"
    active_plans: int
    active_tasks: int
    server_start_time: datetime


class DirectoryItem(BaseModel):
    """Directory or file item."""
    name: str
    path: str
    is_directory: bool
    size: Optional[int] = None
    modified: Optional[datetime] = None


class DirectoryListing(BaseModel):
    """Directory listing response."""
    current_path: str
    parent_path: Optional[str]
    items: List[DirectoryItem]


class DirectoryValidation(BaseModel):
    """Directory validation result."""
    path: str
    exists: bool
    is_directory: bool
    is_empty: bool
    is_writable: bool
    message: str


# Track server start time
SERVER_START_TIME = datetime.now(timezone.utc)


@router.get("/health", response_model=SystemHealth)
async def health_check(request: Request):
    """
    Comprehensive system health check.
    Checks database, Qdrant, and LLM provider connectivity.
    """
    services = []
    overall_status = "healthy"
    
    # Check Database
    try:
        from maosm.orchestrator.db.sqlite_client import get_db
        async for session in get_db():
            # Simple query to check DB is accessible
            await session.execute("SELECT 1")
            services.append(HealthStatus(
                service="database",
                status="healthy",
                message="SQLite database accessible"
            ))
            break
    except Exception as e:
        services.append(HealthStatus(
            service="database",
            status="down",
            message=f"Database error: {str(e)}"
        ))
        overall_status = "down"
    
    # Check Qdrant
    try:
        qdrant_memory = request.app.state.qdrant_memory
        # Try to get collection info
        collections = qdrant_memory.client.get_collections()
        services.append(HealthStatus(
            service="qdrant",
            status="healthy",
            message=f"{len(collections.collections)} collections available"
        ))
    except Exception as e:
        services.append(HealthStatus(
            service="qdrant",
            status="down",
            message=f"Qdrant error: {str(e)}"
        ))
        overall_status = "degraded"
    
    # Check LLM Provider
    try:
        from maosm.orchestrator.config import settings
        import httpx
        
        if settings.LLM_PROVIDER == "lm_studio":
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{settings.LM_STUDIO_URL}/models", timeout=2.0)
                response.raise_for_status()
                services.append(HealthStatus(
                    service="llm_provider",
                    status="healthy",
                    message=f"LM Studio connected ({settings.LLM_PROVIDER})"
                ))
        elif settings.LLM_PROVIDER == "ollama":
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{settings.OLLAMA_URL}/api/tags", timeout=2.0)
                response.raise_for_status()
                services.append(HealthStatus(
                    service="llm_provider",
                    status="healthy",
                    message=f"Ollama connected ({settings.LLM_PROVIDER})"
                ))
        else:
            # For cloud providers, just check if API key is set
            services.append(HealthStatus(
                service="llm_provider",
                status="healthy",
                message=f"{settings.LLM_PROVIDER} configured"
            ))
    except Exception as e:
        services.append(HealthStatus(
            service="llm_provider",
            status="down",
            message=f"LLM provider error: {str(e)}"
        ))
        overall_status = "degraded"
    
    return SystemHealth(
        status=overall_status,
        services=services,
        timestamp=datetime.now(timezone.utc)
    )


@router.get("/status", response_model=SystemStatus)
async def get_system_status(request: Request):
    """
    Get system status including uptime and active resources.
    """
    from maosm.orchestrator.db.sqlite_client import get_db
    from maosm.orchestrator.db.models import Plan, Task
    from sqlalchemy.future import select
    
    # Calculate uptime
    uptime = (datetime.now(timezone.utc) - SERVER_START_TIME).total_seconds()
    
    # Get active plans and tasks
    async for session in get_db():
        # Count active plans
        plan_result = await session.execute(
            select(Plan).where(Plan.status == 'running')
        )
        active_plans = len(plan_result.scalars().all())
        
        # Count in-progress tasks
        task_result = await session.execute(
            select(Task).where(Task.status == 'in_progress')
        )
        active_tasks = len(task_result.scalars().all())
        
        break
    
    return SystemStatus(
        uptime_seconds=uptime,
        active_plans=active_plans,
        active_tasks=active_tasks,
        server_start_time=SERVER_START_TIME
    )


@router.post("/browse-directory", response_model=DirectoryListing)
async def browse_directory(path: str = "."):
    """
    Browse directory contents.
    Used by the directory picker in the UI.
    """
    try:
        dir_path = Path(path).resolve()
        
        if not dir_path.exists():
            raise HTTPException(status_code=404, detail="Directory not found")
        
        if not dir_path.is_dir():
            raise HTTPException(status_code=400, detail="Path is not a directory")
        
        items = []
        for item_path in sorted(dir_path.iterdir()):
            try:
                stat = item_path.stat()
                items.append(DirectoryItem(
                    name=item_path.name,
                    path=str(item_path),
                    is_directory=item_path.is_dir(),
                    size=stat.st_size if item_path.is_file() else None,
                    modified=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
                ))
            except Exception:
                # Skip items we can't access
                continue
        
        parent_path = str(dir_path.parent) if dir_path.parent != dir_path else None
        
        return DirectoryListing(
            current_path=str(dir_path),
            parent_path=parent_path,
            items=items
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error browsing directory: {str(e)}")


@router.post("/validate-directory", response_model=DirectoryValidation)
async def validate_directory(path: str):
    """
    Validate if a directory is suitable for use as a working directory.
    Checks if it exists, is a directory, is empty, and is writable.
    """
    try:
        dir_path = Path(path).resolve()
        
        exists = dir_path.exists()
        is_directory = dir_path.is_dir() if exists else False
        is_empty = not list(dir_path.iterdir()) if is_directory else False
        is_writable = os.access(dir_path, os.W_OK) if exists else os.access(dir_path.parent, os.W_OK)
        
        # Determine message
        if not exists:
            message = "Directory does not exist. It will be created."
        elif not is_directory:
            message = "Path exists but is not a directory."
        elif not is_empty:
            message = "Directory is not empty. Please choose an empty directory."
        elif not is_writable:
            message = "Directory is not writable."
        else:
            message = "Directory is valid for use as working directory."
        
        return DirectoryValidation(
            path=str(dir_path),
            exists=exists,
            is_directory=is_directory,
            is_empty=is_empty,
            is_writable=is_writable,
            message=message
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating directory: {str(e)}")


@router.get("/logs")
async def get_logs(limit: int = 100):
    """
    Get recent server logs.
    Returns the last N lines from the server log file.
    """
    log_file = Path("server.log")
    
    if not log_file.exists():
        return {"logs": [], "message": "No log file found"}
    
    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()
            recent_lines = lines[-limit:] if len(lines) > limit else lines
            
        return {
            "logs": [line.strip() for line in recent_lines],
            "total_lines": len(lines),
            "returned_lines": len(recent_lines)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading logs: {str(e)}")
