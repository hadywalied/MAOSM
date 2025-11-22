import json
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from maosm.planner.plan_to_tasks import breakdown_plan_to_tasks
from maosm.planner.planner_agent import PlannerAgent


@pytest.mark.asyncio
async def test_planner_agent_generates_plan(qdrant_memory_instance, mocker):
    """
    Tests that the PlannerAgent can generate a plan from a goal.
    """
    with open("maosm/planner/examples/sample_plan.json", "r") as f:
        mock_plan = json.load(f)

    # Mock the http call
    mocker.patch("httpx.AsyncClient.post", new_callable=AsyncMock, return_value=MagicMock(spec=httpx.Response, status_code=200, json=lambda: {"choices": [{"message": {"content": json.dumps(mock_plan)}}]}))

    agent = PlannerAgent(memory=qdrant_memory_instance)
    goal = "Test goal for planning"
    plan = await agent.generate_plan(goal)

    assert plan is not None
    assert isinstance(plan, dict)
    assert "name" in plan
    assert "phases" in plan
    assert isinstance(plan["phases"], list)
    assert len(plan["phases"]) > 0
    assert "milestones" in plan["phases"][0]
    assert isinstance(plan["phases"][0]["milestones"], list)
    assert len(plan["phases"][0]["milestones"]) > 0
    assert "tasks" in plan["phases"][0]["milestones"][0]
    assert isinstance(plan["phases"][0]["milestones"][0]["tasks"], list)
    assert len(plan["phases"][0]["milestones"][0]["tasks"]) > 0

@pytest.mark.asyncio
async def test_breakdown_plan_to_tasks():
    """
    Tests that a hierarchical plan can be successfully broken down into a flat list of tasks.
    """
    # Load the hierarchical sample plan directly
    with open("maosm/planner/examples/sample_plan.json", "r") as f:
        hierarchical_plan = json.load(f)

    tasks = breakdown_plan_to_tasks(hierarchical_plan, "plan-test-123")

    assert tasks is not None
    assert isinstance(tasks, list)
    assert len(tasks) > 0

    first_task = tasks[0]
    assert "id" in first_task
    assert "plan_id" in first_task
    assert first_task["plan_id"] == "plan-test-123"
    assert "title" in first_task
