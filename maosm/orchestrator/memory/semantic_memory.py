import json
import uuid
from datetime import UTC, datetime
from typing import List

import httpx
from qdrant_client import models

from maosm.orchestrator.config import settings
from maosm.orchestrator.db.models import Task
from maosm.orchestrator.memory.qdrant_client import QdrantMemory


class SemanticMemoryService:
    """
    Service for creating and storing semantic memory summaries.
    Periodically summarizes project state from recent task completions.
    """

    def __init__(self, memory: QdrantMemory):
        self.memory = memory

    async def create_summary(self, plan_id: str, recent_tasks: List[Task]) -> str:
        """
        Creates a high-level summary of project progress.
        
        Args:
            plan_id: The plan ID
            recent_tasks: List of recently completed tasks
            
        Returns:
            Summary string
        """
        if not recent_tasks:
            return "No recent task completions to summarize."

        # Build context from tasks
        task_summaries = []
        for task in recent_tasks:
            task_summaries.append(f"- {task.title}: {task.status}")

        task_context = "\n".join(task_summaries)

        prompt = f"""
        You are a project summarization agent. Your job is to create a concise, high-level summary 
        of project progress based on recently completed tasks.
        
        Plan ID: {plan_id}
        Recent Tasks:
        {task_context}
        
        Create a 2-3 sentence summary that captures:
        1. What has been accomplished
        2. Current project state
        3. Any notable patterns or blockers
        
        Respond with JSON:
        {{
            "summary": "Your concise summary here",
            "key_accomplishments": ["accomplishment 1", "accomplishment 2"],
            "blockers": ["blocker 1" or "none"]
        }}
        """

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"http://{settings.LM_STUDIO_API_URL}/chat/completions",
                    json={
                        "model": settings.PLANNER_MODEL,
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": {"type": "json_object"},
                    },
                    timeout=60,
                )
                response.raise_for_status()
                llm_response = response.json()
                content = llm_response['choices'][0]['message']['content']
                summary_data = json.loads(content)
                return summary_data.get("summary", "Summary generation failed")
        except Exception as e:
            print(f"Semantic summary LLM call failed: {e}")
            return f"Failed to generate summary: {str(e)}"

    async def store_summary(self, plan_id: str, summary: str, completed_task_ids: List[str]):
        """
        Stores a semantic summary in Qdrant.
        
        Args:
            plan_id: The plan ID
            summary: The summary text
            completed_task_ids: List of task IDs that were summarized
        """
        print(f"Storing semantic summary for plan {plan_id}")

        try:
            # Generate embedding
            embedding = self.memory.embedding_service.generate_embedding(summary)

            # Store in Qdrant
            self.memory.client.upsert(
                collection_name="semantic_notes_index",
                points=[
                    models.PointStruct(
                        id=str(uuid.uuid4()),
                        vector=embedding,
                        payload={
                            "plan_id": plan_id,
                            "summary": summary,
                            "tasks_covered": completed_task_ids,
                            "created_at": datetime.now(UTC).isoformat(),
                            "type": "project_summary"
                        }
                    )
                ]
            )
            print(f"✓ Semantic summary stored for plan {plan_id}")
        except Exception as e:
            print(f"Failed to store semantic summary: {e}")
