import uuid
from datetime import UTC, datetime

def breakdown_plan_to_tasks(plan: dict, plan_id: str) -> list[dict]:
    """
    Breaks down a hierarchical plan JSON (phases -> milestones -> tasks) into a
    flat list of task records ready for database insertion.
    """
    tasks = []
    # Use a set to keep track of task titles we've already added to avoid duplicates from dependencies
    task_titles = set()

    for phase in plan.get("phases", []):
        for milestone in phase.get("milestones", []):
            for task_detail in milestone.get("tasks", []):
                task_title = task_detail.get("title")
                if not task_title or task_title in task_titles:
                    continue

                task_titles.add(task_title)
                task = {
                    "id": str(uuid.uuid4()),
                    "plan_id": plan_id,
                    "title": task_title,
                    "description": task_detail.get("description", "No description provided."),
                    "inputs": "[]",  # Placeholder
                    "outputs": "[]", # Placeholder
                    "est_hours": 1.0, # Placeholder
                    "risk": "low",    # Placeholder
                    "validation_query": task_detail.get("validation_query", f"Is the task '{task_title}' complete?"),
                    "dependencies": "[]", # Placeholder for now
                    "status": "pending",
                    "created_at": datetime.now(UTC),
                    "updated_at": datetime.now(UTC),
                }
                tasks.append(task)
    return tasks
