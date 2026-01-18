from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON, Time
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base


class Goal(Base):
    """Goal model representing user's high-level objectives"""
    __tablename__ = "goals"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False)  # fitness, career, learning, personal
    deadline = Column(DateTime, nullable=True)
    priority = Column(Integer, default=3)  # 1-5 scale, 5 being highest
    status = Column(String(20), default="active")  # active, completed, paused, abandoned
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tasks = relationship("Task", back_populates="goal", cascade="all, delete-orphan")


class Task(Base):
    """Task model representing individual actionable items"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    goal_id = Column(Integer, ForeignKey("goals.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)
    start_time = Column(Time, nullable=True)  # Start time for the task (e.g., 09:00)
    end_time = Column(Time, nullable=True)    # End time for the task (e.g., 10:00)
    estimated_duration_minutes = Column(Integer, nullable=True)
    status = Column(String(20), default="pending")  # pending, in_progress, completed, cancelled
    priority = Column(Integer, default=3)  # 1-5 scale
    completed_at = Column(DateTime, nullable=True)
    time_spent_minutes = Column(Integer, default=0)
    
    # AI-related metadata
    ai_generated = Column(Boolean, default=False)
    ai_metadata = Column(JSON, nullable=True)  # Store AI reasoning, suggestions, etc.
    
    # User feedback
    difficulty_rating = Column(Integer, nullable=True)  # 1-5 scale
    relevance_rating = Column(Integer, nullable=True)  # 1-5 scale
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    goal = relationship("Goal", back_populates="tasks")
