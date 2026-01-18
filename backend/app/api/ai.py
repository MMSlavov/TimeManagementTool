from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.db.session import get_db
from app.schemas.schemas import Task, TaskCreate
from app.api import crud
from app.models.models import Goal, Task as TaskModel
from app.services.ai_service import ai_service

router = APIRouter()

@router.post("/generate-tasks-for-day", response_model=List[Task])
async def generate_tasks_for_day(
    target_date: str,
    db: Session = Depends(get_db)
):
    """
    Generate AI-powered tasks for a selected day based on all active goals
    
    This endpoint:
    1. Deletes all existing AI-generated tasks for the selected day
    2. Fetches all active goals
    3. Uses AI to analyze the goals and generate actionable tasks for the specific day with time scheduling
    4. Creates tasks for each active goal in the database
    5. Returns all created tasks
    
    Args:
        target_date: ISO date string (YYYY-MM-DD) for the day to generate tasks for
    """
    
    # Parse target_date
    try:
        target_datetime = datetime.fromisoformat(target_date)
        target_date_obj = target_datetime.date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD format.")
    
    # Delete existing AI-generated tasks for this day
    try:
        # Find all tasks for this day
        tasks_for_day = db.query(TaskModel).filter(
            TaskModel.due_date >= datetime.combine(target_date_obj, datetime.min.time()),
            TaskModel.due_date < datetime.combine(target_date_obj + timedelta(days=1), datetime.min.time()),
            TaskModel.ai_generated == True
        ).all()
        
        for task in tasks_for_day:
            db.delete(task)
        
        db.commit()
        print(f"[DEBUG] Deleted {len(tasks_for_day)} existing AI-generated tasks for {target_date}")
    except Exception as e:
        print(f"[WARNING] Failed to delete existing tasks: {e}")
    
    # Fetch all active goals
    active_goals = db.query(Goal).filter(
        Goal.status == "active"
    ).all()
    
    if not active_goals:
        raise HTTPException(status_code=404, detail="No active goals found")
    
    try:
        all_created_tasks = []
        
        # Generate tasks for each active goal
        for goal in active_goals:
            generated_tasks = await ai_service.generate_tasks_from_goal(
                goal_title=goal.title,
                goal_description=goal.description or "",
                goal_category=goal.category,
                goal_deadline=goal.deadline,
                goal_priority=goal.priority,
                target_date=target_datetime
            )
            
            # Create tasks in database
            for task_data in generated_tasks:
                task_create = TaskCreate(
                    goal_id=goal.id,
                    title=task_data['title'],
                    description=task_data['description'],
                    due_date=task_data['due_date'],
                    start_time=task_data.get('start_time'),
                    end_time=task_data.get('end_time'),
                    estimated_duration_minutes=task_data['estimated_duration_minutes'],
                    priority=task_data['priority']
                )
                
                db_task = crud.create_task(db, task_create)
                
                # Update with AI metadata
                db_task.ai_generated = True
                db_task.ai_metadata = task_data.get('ai_metadata', {})
                db.commit()
                db.refresh(db_task)
                
                all_created_tasks.append(db_task)
        
        return all_created_tasks
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to generate tasks for day: {str(e)}"
        )
