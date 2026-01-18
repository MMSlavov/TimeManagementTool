from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.schemas import Goal, GoalCreate, GoalUpdate, GoalWithTasks
from app.api import crud

router = APIRouter()


@router.get("/", response_model=List[Goal])
def read_goals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all goals"""
    goals = crud.get_goals(db, skip=skip, limit=limit)
    return goals


@router.get("/{goal_id}", response_model=GoalWithTasks)
def read_goal(goal_id: int, db: Session = Depends(get_db)):
    """Get a specific goal with its tasks"""
    db_goal = crud.get_goal(db, goal_id=goal_id)
    if db_goal is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    return db_goal


@router.post("/", response_model=Goal, status_code=status.HTTP_201_CREATED)
def create_goal(goal: GoalCreate, db: Session = Depends(get_db)):
    """Create a new goal"""
    return crud.create_goal(db=db, goal=goal)


@router.put("/{goal_id}", response_model=Goal)
def update_goal(goal_id: int, goal: GoalUpdate, db: Session = Depends(get_db)):
    """Update an existing goal"""
    db_goal = crud.update_goal(db, goal_id=goal_id, goal=goal)
    if db_goal is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    return db_goal


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    """Delete a goal"""
    success = crud.delete_goal(db, goal_id=goal_id)
    if not success:
        raise HTTPException(status_code=404, detail="Goal not found")
    return None
