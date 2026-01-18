from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.models.models import Goal, Task
from app.schemas.schemas import GoalCreate, GoalUpdate, TaskCreate, TaskUpdate


# Goal CRUD operations
def get_goal(db: Session, goal_id: int) -> Optional[Goal]:
    """Get a single goal by ID"""
    return db.query(Goal).filter(Goal.id == goal_id).first()


def get_goals(db: Session, skip: int = 0, limit: int = 100) -> List[Goal]:
    """Get all goals with pagination"""
    return db.query(Goal).offset(skip).limit(limit).all()


def create_goal(db: Session, goal: GoalCreate) -> Goal:
    """Create a new goal"""
    db_goal = Goal(**goal.model_dump())
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal


def update_goal(db: Session, goal_id: int, goal: GoalUpdate) -> Optional[Goal]:
    """Update an existing goal"""
    db_goal = get_goal(db, goal_id)
    if not db_goal:
        return None
    
    update_data = goal.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_goal, field, value)
    
    db_goal.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_goal)
    return db_goal


def delete_goal(db: Session, goal_id: int) -> bool:
    """Delete a goal"""
    db_goal = get_goal(db, goal_id)
    if not db_goal:
        return False
    
    db.delete(db_goal)
    db.commit()
    return True


# Task CRUD operations
def get_task(db: Session, task_id: int) -> Optional[Task]:
    """Get a single task by ID"""
    return db.query(Task).filter(Task.id == task_id).first()


def get_tasks(db: Session, goal_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[Task]:
    """Get all tasks, optionally filtered by goal_id"""
    query = db.query(Task)
    if goal_id:
        query = query.filter(Task.goal_id == goal_id)
    return query.offset(skip).limit(limit).all()


def create_task(db: Session, task: TaskCreate) -> Task:
    """Create a new task"""
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def update_task(db: Session, task_id: int, task: TaskUpdate) -> Optional[Task]:
    """Update an existing task"""
    db_task = get_task(db, task_id)
    if not db_task:
        return None
    
    update_data = task.model_dump(exclude_unset=True)
    
    # Auto-set completed_at if status changed to completed
    if "status" in update_data and update_data["status"] == "completed" and not db_task.completed_at:
        update_data["completed_at"] = datetime.utcnow()
    
    for field, value in update_data.items():
        setattr(db_task, field, value)
    
    db_task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int) -> bool:
    """Delete a task"""
    db_task = get_task(db, task_id)
    if not db_task:
        return False
    
    db.delete(db_task)
    db.commit()
    return True
