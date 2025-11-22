from unittest.mock import AsyncMock, MagicMock

import pytest

from maosm.orchestrator.db.models import Task
from maosm.orchestrator.scheduler import Scheduler


@pytest.mark.asyncio
async def test_scheduler_logic(mocker):
    """
    Tests the Scheduler's logic for fetching tasks and checking dependencies.
    """
    # Mock DB Session
    mock_session = AsyncMock()

    async def mock_get_db():
        yield mock_session

    mocker.patch("maosm.orchestrator.scheduler.get_db", side_effect=mock_get_db)

    # Mock Tasks
    task1 = Task(id="t1", title="Task 1", status="pending", dependencies="[]")
    task2 = Task(id="t2", title="Task 2", status="pending", dependencies='["t1"]')

    # Mock select execution
    # First call: fetch pending tasks (returns t1, t2)
    # Second call: check dependencies for t1 (no deps) -> True
    # Third call: check dependencies for t2 (t1) -> fetch t1 -> t1 is pending -> False

    # We need to be careful with mocking the async iterator of scalars()
    mock_result_pending = MagicMock()
    mock_result_pending.scalars().all.return_value = [task1, task2]

    mock_result_t1 = MagicMock()
    mock_result_t1.scalars().first.return_value = task1

    mock_session.execute.side_effect = [
        mock_result_pending, # 1. process_pending_tasks: fetch pending
        # check deps for t1: no query
        # 2. check deps for t2: query t1
        mock_result_t1,
        # 3. dispatch_task(t1): fetch task
        mock_result_t1,
        # 4. dispatch_task(t1): any other queries? No, just commits.
    ]

    # Mock ExecutorAgent
    mock_agent = MagicMock()
    mock_agent.execute = AsyncMock(return_value={"status": "completed"})
    mocker.patch("maosm.orchestrator.scheduler.ExecutorAgent", return_value=mock_agent)

    # Mock App State
    mock_app_state = MagicMock()

    scheduler = Scheduler(mock_app_state)

    # We mock dispatch_task to avoid complex DB interactions inside it during this test,
    # or we can test dispatch_task separately.
    # Let's patch dispatch_task
    mock_dispatch = mocker.patch.object(scheduler, "dispatch_task", side_effect=AsyncMock())

    # Run process_pending_tasks once
    await scheduler.process_pending_tasks()

    # t1 should be dispatched because it has no dependencies
    # t2 should NOT be dispatched because t1 is pending

    # Verify dispatch called for t1
    mock_dispatch.assert_any_call("t1")

    # Verify dispatch NOT called for t2
    # We can check call args
    calls = mock_dispatch.call_args_list
    assert len(calls) == 1
    assert calls[0][0][0] == "t1"

@pytest.mark.asyncio
async def test_scheduler_dispatch(mocker):
    """
    Tests the dispatch_task method.
    """
    mock_session = AsyncMock()

    async def mock_get_db():
        yield mock_session

    mocker.patch("maosm.orchestrator.scheduler.get_db", side_effect=mock_get_db)

    task = Task(id="t1", title="Task 1", status="pending")
    mock_result = MagicMock()
    mock_result.scalars().first.return_value = task
    mock_session.execute.return_value = mock_result

    mock_agent = MagicMock()
    mock_agent.execute = AsyncMock(return_value={"status": "completed"})
    mocker.patch("maosm.orchestrator.scheduler.ExecutorAgent", return_value=mock_agent)

    mock_app_state = MagicMock()
    scheduler = Scheduler(mock_app_state)

    await scheduler.dispatch_task("t1")

    assert task.status == "completed"
    mock_agent.execute.assert_called_once()
