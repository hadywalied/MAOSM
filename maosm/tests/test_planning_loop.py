import json
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_plan_e2e(test_client: AsyncClient, mocker):
    """
    End-to-end test for the planning loop.
    It mocks the LLM call to return a predictable plan.
    """
    # 1. Mock the PlannerAgent's generate_plan method
    with open("maosm/planner/examples/sample_plan.json", "r") as f:
        mock_plan = json.load(f)

    # Use AsyncMock to return the plan when awaited
    async_mock = AsyncMock(return_value=mock_plan)

    mocker.patch(
        "maosm.planner.planner_agent.PlannerAgent.generate_plan",
        new=async_mock
    )

    # 2. Call the /plans endpoint
    goal = "Test creating a full plan"
    response = await test_client.post("/plans/", json={"goal": goal})

    # 3. Assert the response
    assert response.status_code == 201
    response_json = response.json()
    assert response_json["name"] == "Build and deploy a user analytics microservice" # From the mock plan
    assert response_json["id"].startswith("plan-")

