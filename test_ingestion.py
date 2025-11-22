import asyncio
import os

import httpx


async def test_ingestion():
    base_url = "http://localhost:8000"

    print("=" * 50)
    print("Testing Knowledge Ingestion")
    print("=" * 50)

    # Create a dummy file
    filename = "test_doc.md"
    content = """
    # MAOSM Architecture
    
    The Multi-Agent Orchestrator with Semantic Memory (MAOSM) is designed to enable small LLMs to handle complex tasks.
    
    ## Components
    1. Planner Agent: Creates hierarchical plans.
    2. Executor Agents: Execute tasks using tools.
    3. Qdrant: Vector database for memory.
    
    ## Memory Types
    - Episodic: Logs of past actions.
    - Semantic: High-level summaries.
    - Knowledge: External documentation (like this file).
    """

    with open(filename, "w") as f:
        f.write(content)

    print(f"\n[1/2] Uploading {filename}...")

    async with httpx.AsyncClient(timeout=120.0) as client:
        with open(filename, "rb") as f:
            files = {"files": (filename, f, "text/markdown")}
            response = await client.post(
                f"{base_url}/knowledge/ingest",
                files=files,
                data={"tags": "architecture,test"}
            )

        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 200:
            print("\n[2/2] Verifying Search (via Qdrant API)...")
            # We can't easily search via API yet (no search endpoint exposed),
            # but a successful 200 OK from ingest means it hit Qdrant.
            # We could add a search endpoint later.
            print("✓ Ingestion successful (assuming 200 OK)")

    os.remove(filename)

if __name__ == "__main__":
    asyncio.run(test_ingestion())
