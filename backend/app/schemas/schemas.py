from pydantic import BaseModel, Field
from datetime import datetime, time
from typing import Optional, List


# Goal Schemas
class GoalBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: str = Field(..., min_length=1, max_length=50)
    deadline: Optional[datetime] = None
    priority: int = Field(default=3, ge=1, le=5)


class GoalCreate(GoalBase):
    pass


class GoalUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    deadline: Optional[datetime] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    status: Optional[str] = None


class Goal(GoalBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Task Schemas
class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    start_time: Optional[time] = None  # Start time (e.g., 09:00)
    end_time: Optional[time] = None    # End time (e.g., 10:00)
    estimated_duration_minutes: Optional[int] = Field(None, ge=1)
    priority: int = Field(default=3, ge=1, le=5)


class TaskCreate(TaskBase):
    goal_id: int


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    status: Optional[str] = None
    completed_at: Optional[datetime] = None
    time_spent_minutes: Optional[int] = Field(None, ge=0)
    difficulty_rating: Optional[int] = Field(None, ge=1, le=5)
    relevance_rating: Optional[int] = Field(None, ge=1, le=5)


class Task(TaskBase):
    id: int
    goal_id: int
    status: str
    completed_at: Optional[datetime]
    time_spent_minutes: int
    ai_generated: bool
    ai_metadata: Optional[dict]
    difficulty_rating: Optional[int]
    relevance_rating: Optional[int]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Response schemas with relationships
class GoalWithTasks(Goal):
    tasks: List[Task] = []
    
    class Config:
        from_attributes = True
