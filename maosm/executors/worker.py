import asyncio
import time

from .executor_agent import ExecutorAgent


class TaskQueue:
    """
    A simple, in-memory task queue for demonstration purposes.
    In a real system, this would be backed by SQLite or Redis.
    """
    def __init__(self, initial_tasks: list = None):
        self._queue = asyncio.Queue()
        if initial_tasks:
            for task in initial_tasks:
                self._queue.put_nowait(task)

    async def get_task(self):
        """Get a task from the queue."""
        return await self._queue.get()

    async def put_task(self, task):
        """Add a task to the queue."""
        await self._queue.put(task)

    def empty(self):
        return self._queue.empty()

async def worker(worker_id: int, queue: TaskQueue):
    """
    A worker function that continuously fetches and executes tasks.
    """
    print(f"Worker {worker_id} started")
    while not queue.empty():
        try:
            task = await queue.get_task()
            print(f"Worker {worker_id} picked up task: {task['title']}")

            agent = ExecutorAgent(task=task)
            result = await agent.execute()

            # In a real system, we'd update the task status in the DB here
            print(f"Worker {worker_id} completed task: {task['title']} with status: {result['status']}")

            await asyncio.sleep(1) # Simulate I/O or other work

        except asyncio.CancelledError:
            print(f"Worker {worker_id} cancelled.")
            break
        except Exception as e:
            print(f"Worker {worker_id} encountered an error: {e}")
            # In a real system, handle task failure, maybe put it in a DLQ

    print(f"Worker {worker_id} finished all tasks.")


async def main():
    """
    Main function to run the workers and the task queue.
    """
    # Sample tasks from the plan breakdown
    sample_tasks = [
        {'id': 'task-001', 'title': 'Gather functional requirements'},
        {'id': 'task-002', 'title': 'Design events table'},
        {'id': 'task-003', 'title': 'Implement /events endpoint'},
        {'id': 'task-004', 'title': 'Write unit tests for /events'},
    ]

    task_queue = TaskQueue(initial_tasks=sample_tasks)

    num_workers = 2
    worker_tasks = []
    for i in range(num_workers):
        task = asyncio.create_task(worker(worker_id=i + 1, queue=task_queue))
        worker_tasks.append(task)

    await asyncio.gather(*worker_tasks)


if __name__ == "__main__":
    start_time = time.time()
    asyncio.run(main())
    end_time = time.time()
    print(f"Completed all work in {end_time - start_time:.2f} seconds.")
