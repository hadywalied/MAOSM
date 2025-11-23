import asyncio
import json

from sqlalchemy.future import select

from maosm.executors.executor_agent import ExecutorAgent
from maosm.orchestrator.memory.semantic_memory import SemanticMemoryService

from .db.models import Task
from .db.sqlite_client import get_db


class Scheduler:
    """
    Scheduler for managing task execution.
    Polls for pending tasks and dispatches them to ExecutorAgents.
    """
    MAX_RETRIES = 3  # Maximum retry attempts before moving to DLQ
    SUMMARY_THRESHOLD = 5  # Create semantic summary every N completed tasks

    def __init__(self, app_state):
        self.app_state = app_state
        self.running = False
        self.completed_tasks_since_summary = {}  # Track per plan_id

    async def run_loop(self):
        """
        Main loop for the scheduler.
        """
        self.running = True
        print("Scheduler started.")
        try:
            while self.running:
                await self.process_pending_tasks()
                await asyncio.sleep(5) # Poll every 5 seconds

        except Exception as e:
            print(f"Scheduler error: {e}")

            await asyncio.sleep(5) # Poll every 5 seconds

    async def process_pending_tasks(self):
        """
        Fetches pending tasks and dispatches them if dependencies are met.
        """
        async for session in get_db():
            # Fetch all pending tasks for RUNNING plans only
            from .db.models import Plan
            result = await session.execute(
                select(Task)
                .join(Plan, Task.plan_id == Plan.id)
                .where(
                    Task.status.in_(['pending', 'failed']),
                    Plan.status == 'running'
                )
            )
            pending_tasks = result.scalars().all()

            for task in pending_tasks:
                # Handle failed tasks with DLQ logic
                if task.status == 'failed':
                    await self.handle_failed_task(session, task)
                    continue

                # Dispatch pending tasks if dependencies are met
                if await self.check_dependencies(session, task):
                    # Dispatch task
                    asyncio.create_task(self.dispatch_task(task.id))

    async def handle_failed_task(self, session, task: Task):
        """
        Handles failed tasks with retry and DLQ logic.
        """
        task.retry_count += 1

        if task.retry_count >= self.MAX_RETRIES:
            print(f"Task {task.id} moved to DLQ after {task.retry_count} retries")
            task.status = 'dlq'
        else:
            print(f"Task {task.id} retry {task.retry_count}/{self.MAX_RETRIES}")
            task.status = 'pending'  # Retry

        await session.commit()

    async def check_dependencies(self, session, task: Task) -> bool:
        """
        Checks if all dependencies for a task are completed.
        """
        dependencies = json.loads(task.dependencies or "[]")
        if not dependencies:
            return True

        # Check if all dependent tasks are completed
        # This query could be optimized
        for dep_id in dependencies:
            result = await session.execute(select(Task).where(Task.id == dep_id))
            dep_task = result.scalars().first()
            if not dep_task or dep_task.status != 'completed':
                return False

        return True

    async def dispatch_task(self, task_id: str):
        """
        Instantiates an ExecutorAgent and runs the task.
        """
        print(f"Dispatching task {task_id}...")

        # We need a new session for the execution context to update status
        async for session in get_db():
            result = await session.execute(select(Task).where(Task.id == task_id))
            task = result.scalars().first()

            if not task:
                print(f"Task {task_id} not found during dispatch.")
                return

            # Update status to in_progress
            task.status = 'in_progress'
            await session.commit()

            # Convert SQLAlchemy model to dict for Agent
            task_dict = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "validation_query": task.validation_query
            }

            # Fetch plan to get working_directory and constraints
            from .db.models import Plan
            result_plan = await session.execute(select(Plan).where(Plan.id == task.plan_id))
            plan = result_plan.scalars().first()
            working_directory = plan.working_directory if plan else None
            constraints = plan.constraints if plan else None

            # Instantiate Executor Agent
            # We access memory from app_state passed during init
            memory = self.app_state.qdrant_memory
            agent = ExecutorAgent(
                task=task_dict, 
                memory=memory, 
                working_directory=working_directory,
                constraints=constraints
            )

            try:
                result = await agent.execute()

                # Update task status based on result
                if result['status'] == 'completed':
                    task.status = 'completed'
                    task.retry_count = 0  # Reset retry count on success

                    # Track completions for semantic summary
                    plan_id = task.plan_id
                    if plan_id not in self.completed_tasks_since_summary:
                        self.completed_tasks_since_summary[plan_id] = []
                    self.completed_tasks_since_summary[plan_id].append(task.id)

                    # Check if we should create a semantic summary
                    if len(self.completed_tasks_since_summary[plan_id]) >= self.SUMMARY_THRESHOLD:
                        await self.create_semantic_summary(session, plan_id)
                        self.completed_tasks_since_summary[plan_id] = []  # Reset counter
                else:
                    task.status = 'failed'
                    task.last_error = result.get('error', 'Unknown error')

                await session.commit()
                print(f"Task {task_id} execution finished with status: {task.status}")
                
                # Check if all tasks in the plan are done and update plan status
                await self.check_and_update_plan_status(session, task.plan_id)

            except Exception as e:
                print(f"Task {task_id} execution failed: {e}")
                task.status = 'failed'
                task.last_error = str(e)
                await session.commit()
                
                # Check plan status even on failure
                await self.check_and_update_plan_status(session, task.plan_id)

    async def check_and_update_plan_status(self, session, plan_id: str):
        """
        Checks if all tasks in a plan are in terminal states and updates plan status accordingly.
        - If all tasks completed: plan status = 'completed'
        - If any tasks failed/dlq and no pending tasks: plan status = 'failed'
        """
        from .db.models import Plan
        
        # Get all tasks for this plan
        result = await session.execute(
            select(Task).where(Task.plan_id == plan_id)
        )
        tasks = result.scalars().all()
        
        if not tasks:
            return  # No tasks, nothing to update
        
        # Count task statuses
        completed_count = sum(1 for t in tasks if t.status == 'completed')
        failed_count = sum(1 for t in tasks if t.status in ['failed', 'dlq'])
        pending_count = sum(1 for t in tasks if t.status in ['pending', 'in_progress'])
        
        # Get the plan
        plan_result = await session.execute(
            select(Plan).where(Plan.id == plan_id)
        )
        plan = plan_result.scalars().first()
        
        if not plan:
            return
        
        # Update plan status based on task states
        if completed_count == len(tasks):
            # All tasks completed successfully
            if plan.status != 'completed':
                plan.status = 'completed'
                await session.commit()
                print(f"✓ Plan {plan_id} marked as COMPLETED - all {len(tasks)} tasks done")
        elif pending_count == 0 and failed_count > 0:
            # No pending tasks but some failed
            if plan.status != 'failed':
                plan.status = 'failed'
                await session.commit()
                print(f"✗ Plan {plan_id} marked as FAILED - {failed_count} tasks failed, no pending tasks")

    async def create_semantic_summary(self, session, plan_id: str):
        """
        Creates and stores a semantic summary for the given plan.
        """
        print(f"Creating semantic summary for plan {plan_id}")

        try:
            # Get recently completed tasks for this plan
            result = await session.execute(
                select(Task).where(
                    Task.plan_id == plan_id,
                    Task.status == 'completed'
                ).order_by(Task.updated_at.desc()).limit(self.SUMMARY_THRESHOLD)
            )
            recent_tasks = result.scalars().all()

            if not recent_tasks:
                print("No completed tasks to summarize")
                return

            # Create summary using SemanticMemoryService
            memory = self.app_state.qdrant_memory
            semantic_service = SemanticMemoryService(memory)

            summary = await semantic_service.create_summary(plan_id, recent_tasks)
            completed_ids = [task.id for task in recent_tasks]

            await semantic_service.store_summary(plan_id, summary, completed_ids)
            print(f"✓ Semantic summary created and stored for plan {plan_id}")

        except Exception as e:
            print(f"Failed to create semantic summary: {e}")
