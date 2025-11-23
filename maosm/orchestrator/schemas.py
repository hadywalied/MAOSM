from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    order: Optional[int] = None
    est_hours: Optional[float] = None
    risk: Optional[str] = None
    validation_query: Optional[str] = None
    dependencies: Optional[str] = "[]"

class TaskCreate(TaskBase):
    plan_id: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    order: Optional[int] = None
    est_hours: Optional[float] = None
    risk: Optional[str] = None
    validation_query: Optional[str] = None
    dependencies: Optional[str] = None
    status: Optional[str] = None

class Task(TaskBase):
    id: str
    plan_id: str
    status: str
    order: int
    display_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class PlanBase(BaseModel):
    name: str
    description: Optional[str] = None
    working_directory: Optional[str] = None
    status: str = 'created'

class PlanCreate(PlanBase):
    pass

class Plan(PlanBase):
    id: str
    assumptions: Optional[str] = None
    risks: Optional[str] = None
    working_directory: Optional[str] = None
    status: str
    created_at: datetime
    constraints: Optional[str] = None
    tasks: List[Task] = []

    class Config:
        orm_mode = True
