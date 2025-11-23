from datetime import UTC, datetime

from sqlalchemy import TIMESTAMP, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()
metadata = Base.metadata

class Plan(Base):
    __tablename__ = 'plans'
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    assumptions = Column(Text)
    constraints = Column(Text)
    risks = Column(Text)
    working_directory = Column(String, nullable=True)
    status = Column(String, default='created') # created, running, paused, completed, failed
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(UTC))
    tasks = relationship("Task", back_populates="plan", order_by="Task.display_order")

class Task(Base):
    __tablename__ = 'tasks'
    id = Column(String, primary_key=True)
    plan_id = Column(String, ForeignKey('plans.id'), nullable=False)
    order = Column(Integer, default=0)
    title = Column(String, nullable=False)
    description = Column(Text)
    inputs = Column(Text)
    outputs = Column(Text)
    est_hours = Column(Float)
    risk = Column(String)
    validation_query = Column(Text)
    dependencies = Column(Text, default="[]") # JSON list of task IDs
    status = Column(String, default='pending')  # pending, running, completed, failed, dlq
    retry_count = Column(Integer, default=0)  # Track retry attempts
    last_error = Column(Text, nullable=True)  # Store last error message
    display_order = Column(Integer, default=0)  # Display order in UI
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(UTC))
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))
    plan = relationship("Plan", back_populates="tasks")
    logs = relationship("TaskLog", back_populates="task")

class TaskLog(Base):
    __tablename__ = 'task_logs'
    id = Column(String, primary_key=True)
    task_id = Column(String, ForeignKey('tasks.id'), nullable=False)
    summary = Column(Text)
    outcome = Column(String)
    artifacts = Column(Text)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(UTC))
    task = relationship("Task", back_populates="logs")
