from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from . import (
    router_knowledge,
    router_llm,
    router_memory,
    router_plans,
    router_settings,
    router_system,
    router_tasks,
    router_tools,
)
from .config import settings
from .db.sqlite_client import close_db, init_db
from .memory.qdrant_client import QdrantMemory


@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup
    print("Starting up...")
    await init_db()

    import asyncio

    from .scheduler import Scheduler

    if not hasattr(app.state, "qdrant_memory"):
        print("Initializing Qdrant collections for application...")
        qdrant_memory_instance = QdrantMemory()
        qdrant_memory_instance.initialize_collections()
        app.state.qdrant_memory = qdrant_memory_instance
        print("Qdrant is ready.")
    else:
        print("Qdrant collections already initialized by test fixture.")

    # Initialize and start Scheduler
    scheduler = Scheduler(app.state)
    app.state.scheduler = scheduler
    scheduler_task = asyncio.create_task(scheduler.run_loop())

    yield

    # On shutdown
    print("Shutting down...")
    scheduler.running = False
    await scheduler_task
    await close_db()

app = FastAPI(
    title="MAOSM - Multi-Agent Orchestrator with Semantic Memory",
    description="A system for planning and executing complex tasks using a multi-agent architecture.",
    version="0.1.0",
    lifespan=lifespan,
)


origin_regex = r"^http://(localhost|127\.0\.0\.1)(:\d+)?$"

# In production, you might want specific domains in addition to the regex,
# or rely solely on specific domains.
# origins = [ "https://your-production-domain.com" ]

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=origin_regex, # Use regex instead of static list for localhost
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency function to get Qdrant memory
def get_qdrant_memory(request: Request) -> QdrantMemory:
    """Dependency to get Qdrant memory instance from app state."""
    return request.app.state.qdrant_memory

app.include_router(router_plans.router)
app.include_router(router_tasks.router)
app.include_router(router_tools.router)
app.include_router(router_llm.router)
app.include_router(router_knowledge.router)
app.include_router(router_memory.router)
app.include_router(router_settings.router)
app.include_router(router_system.router)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Multi-Agent Orchestrator"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.SERVER_RELOAD
    )
