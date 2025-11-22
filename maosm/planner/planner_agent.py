from qdrant_client import models
import json
import uuid
from datetime import UTC, datetime
from pathlib import Path

from maosm.llm.provider_factory import create_provider
from maosm.orchestrator.config import settings
from maosm.orchestrator.memory.qdrant_client import QdrantMemory
from maosm.orchestrator.utils import extract_json_from_text


class PlannerAgent:
    """
    The Planner Agent is responsible for generating a hierarchical plan
    for a given project goal.
    """
    def __init__(self, memory: QdrantMemory):
        self.memory = memory
        self.prompts_dir = Path(__file__).parent / "prompts"

        # Initialize LLM provider
        self.llm_provider = self._create_llm_provider()

    def _create_llm_provider(self):
        """Create the appropriate LLM provider based on settings."""
        if settings.LLM_PROVIDER == "lm_studio":
            return create_provider(
                "lm_studio",
                base_url=settings.LM_STUDIO_URL,
                default_model=settings.PLANNER_MODEL,
                timeout=settings.LLM_TIMEOUT
            )
        elif settings.LLM_PROVIDER == "ollama":
            return create_provider(
                "ollama",
                base_url=settings.OLLAMA_URL,
                default_model=settings.PLANNER_MODEL,
                timeout=settings.LLM_TIMEOUT
            )
        elif settings.LLM_PROVIDER == "mistral":
            return create_provider(
                "mistral",
                base_url=settings.MISTRAL_API_BASE_URL,
                api_key=settings.MISTRAL_API_KEY,
                default_model=settings.PLANNER_MODEL
            )
        elif settings.LLM_PROVIDER == "anthropic":
            return create_provider(
                "anthropic",
                api_key=settings.ANTHROPIC_API_KEY
            )
        elif settings.LLM_PROVIDER == "google":
            return create_provider(
                "google",
                api_key=settings.GOOGLE_API_KEY,
                default_model=settings.PLANNER_MODEL
            )
        else:
            raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")

    async def retrieve_context(self, goal: str) -> str:
        """
        Retrieves relevant context from memory (knowledge and episodic) based on the goal.
        """
        print(f"Retrieving context for goal: {goal}")

        # Search in knowledge and episodic memory
        results_knowledge = self.memory.search(
            collection_name="knowledge",
            query_text=goal,
            limit=3
        )

        results_episodic = self.memory.search(
            collection_name="episodic",
            query_text=goal,
            limit=3
        )

        context_parts = []
        if results_knowledge:
            context_parts.append("--- Knowledge Base ---")
            for res in results_knowledge:
                context_parts.append(f"- {res.payload.get('content', '')}")

        if results_episodic:
            context_parts.append("--- Past Episodes ---")
            for res in results_episodic:
                context_parts.append(f"- {res.payload.get('summary', '')} (Outcome: {res.payload.get('outcome', '')})")

        return "\n".join(context_parts) if context_parts else "No specific context found."

    async def store_plan(self, goal: str):
        """
        Stores the generated plan's goal in Qdrant for future semantic search.
        """
        print(f"Storing plan in vector database: {goal}")

        # Generate embedding from the plan goal
        embedding = self.memory.embedding_service.generate_embedding(goal)

        # Store in Qdrant
        plan_id = str(uuid.uuid4())
        try:
            self.memory.get_client().upsert(
                collection_name="plan_index",
                points=[
                    models.PointStruct(
                        id=plan_id,
                        vector=embedding,
                        payload={
                            "goal": goal,
                            "timestamp": datetime.now(UTC).isoformat(),
                        }
                    )
                ]
            )
            print(f"Plan stored with ID: {plan_id}")
        except Exception as e:
            print(f"Failed to store plan: {e}")

    async def generate_plan(self, goal: str, constraints: list[str] = None) -> dict:
        """
        Generates a full hierarchical plan from a high-level goal by calling an LLM.
        """
        print(f"Generating plan for goal: {goal}")

        # 1. Load the planning prompt
        with open(self.prompts_dir / "plan_gen.txt", "r") as f:
            prompt_template = f.read()

        # 2. Retrieve relevant context from memory
        retrieved_context = await self.retrieve_context(goal)

        # 3. Format the prompt
        prompt = prompt_template.format(
            goal=goal,
            constraints=constraints or [],
            context=retrieved_context
        )

    # 4. Call the LLM via provider abstraction
        messages = [{"role": "user", "content": prompt}]
        response = await self.llm_provider.chat_completion(
            messages=messages,
            model=settings.PLANNER_MODEL,
            temperature=0.7,
            max_tokens=4000
        )

        # The response from LM Studio is a stringified JSON inside the content
        plan_json_string = response['choices'][0]['message']['content']
        
        # Clean the response
        plan_json_string = extract_json_from_text(plan_json_string)
        
        plan = json.loads(plan_json_string)

        # Ensure plan has an ID
        if "id" not in plan:
            plan["id"] = f"plan-{uuid.uuid4()}"

        # 5. Store the plan
        await self.store_plan(goal)

        print("Generated plan successfully.")
        return plan

if __name__ == "__main__":
    import asyncio

    # Mock memory for standalone run
    class MockMemory:
        def search(self, **kwargs): return []
        class MockClient:
            def upsert(self, **kwargs): print("Upserted plan")
        client = MockClient()

    async def main():
        agent = PlannerAgent(memory=MockMemory())
        # Mock LLM call
        agent.generate_plan = lambda goal: asyncio.sleep(0.1) or {"goal": goal, "phases": [], "id": "mock-plan"} # type: ignore

        goal = "Build and deploy a user analytics microservice"
        plan = await agent.generate_plan(goal)
        from rich import print
        print(plan)

    asyncio.run(main())
