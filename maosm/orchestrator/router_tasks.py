from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from maosm.orchestrator import schemas

from maosm.orchestrator.db.models import Task
from maosm.orchestrator.db.sqlite_client import get_db

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)

@router.get("/")
async def list_tasks(db: AsyncSession = Depends(get_db)):
    """
    List all tasks.
    """
    result = await db.execute(select(Task))
    tasks = result.scalars().all()
    return tasks

@router.get("/dlq")
async def list_dlq_tasks(db: AsyncSession = Depends(get_db)):
    """
    List all tasks in the Dead Letter Queue.
    """
    result = await db.execute(select(Task).where(Task.status == 'dlq'))
    tasks = result.scalars().all()
    return tasks

@router.post("/dlq/{task_id}/retry")
async def retry_dlq_task(task_id: str, db: AsyncSession = Depends(get_db)):
    """
    Manually retry a task from the DLQ.
    Resets retry_count and status to pending.
    """
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalars().first()

    if not task:
        return {"error": f"Task {task_id} not found"}

    if task.status != 'dlq':
        return {"error": f"Task {task_id} is not in DLQ (status: {task.status})"}

    # Reset for retry
    task.status = 'pending'
    task.retry_count = 0
    task.last_error = None
    await db.commit()

    return {"message": f"Task {task_id} moved from DLQ to pending", "task_id": task_id}

@router.post("/", response_model=schemas.Task)
async def create_task(task: schemas.TaskCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new task manually.
    """
    import uuid
    from datetime import datetime, UTC
    
    new_task = Task(
        id=str(uuid.uuid4()),
        plan_id=task.plan_id,
        title=task.title,
        description=task.description,
        est_hours=task.est_hours,
        risk=task.risk,
        validation_query=task.validation_query,
        dependencies=task.dependencies,
        status='pending',
        created_at=datetime.now(UTC)
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task

@router.get("/{task_id}", response_model=schemas.Task)
async def get_task(task_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get details of a specific task.
    """
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalars().first()

    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    return task

@router.put("/{task_id}", response_model=schemas.Task)
async def update_task(task_id: str, task_update: schemas.TaskUpdate, db: AsyncSession = Depends(get_db)):
    """
    Update a task.
    """
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalars().first()

    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    update_data = task_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)

    await db.commit()
    await db.refresh(task)
    return task

    await db.delete(task)
    await db.commit()
    return {"message": "Task deleted successfully"}


@router.put("/{task_id}/order")
async def update_task_order(task_id: str, new_order: int, db: AsyncSession = Depends(get_db)):
    """
    Update the display order of a task.
    """
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalars().first()

    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    task.display_order = new_order
    await db.commit()
    
    return {"message": "Task order updated", "task_id": task_id, "new_order": new_order}
