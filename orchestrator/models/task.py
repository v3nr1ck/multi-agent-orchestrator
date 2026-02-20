"""
Task models for work items assigned to agents.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, validator


class TaskStatus(Enum):
    """Status of a task."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"


class TaskType(Enum):
    """Type of task."""
    PLANNING = "planning"
    DESIGN = "design"
    DEVELOPMENT = "development"
    TESTING = "testing"
    DEPLOYMENT = "deployment"
    DOCUMENTATION = "documentation"
    REVIEW = "review"
    MAINTENANCE = "maintenance"


class TaskPriority(Enum):
    """Priority of a task."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Task(BaseModel):
    """Model for a work task."""
    
    id: str = Field(..., description="Task ID")
    title: str = Field(..., description="Task title")
    description: str = Field(..., description="Task description")
    type: TaskType = Field(..., description="Task type")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="Task status")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority")
    assigned_agent: Optional[str] = Field(None, description="Assigned agent ID")
    story_id: Optional[str] = Field(None, description="Parent story ID")
    plan_id: Optional[str] = Field(None, description="Parent plan ID")
    estimated_hours: Optional[float] = Field(None, description="Estimated hours to complete")
    actual_hours: Optional[float] = Field(None, description="Actual hours spent")
    dependencies: List[str] = Field(default_factory=list, description="Dependent task IDs")
    artifacts: List[Dict[str, Any]] = Field(default_factory=list, description="Task artifacts")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    started_at: Optional[datetime] = Field(None, description="When task was started")
    completed_at: Optional[datetime] = Field(None, description="When task was completed")
    
    @validator('estimated_hours')
    def validate_estimated_hours(cls, v):
        """Validate estimated hours."""
        if v is not None and v <= 0:
            raise ValueError('Estimated hours must be positive')
        return v
        
    @validator('actual_hours')
    def validate_actual_hours(cls, v):
        """Validate actual hours."""
        if v is not None and v < 0:
            raise ValueError('Actual hours cannot be negative')
        return v
        
    @property
    def is_completed(self) -> bool:
        """Check if task is completed."""
        return self.status == TaskStatus.COMPLETED
        
    @property
    def is_blocked(self) -> bool:
        """Check if task is blocked."""
        return self.status == TaskStatus.BLOCKED
        
    @property
    def duration_days(self) -> Optional[float]:
        """Calculate duration in days if completed."""
        if self.started_at and self.completed_at:
            duration = self.completed_at - self.started_at
            return duration.total_seconds() / (24 * 3600)
        return None
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        schema_extra = {
            "example": {
                "id": "task_001",
                "title": "Implement user registration endpoint",
                "description": "Create POST /api/auth/register endpoint with validation",
                "type": "development",
                "status": "assigned",
                "priority": "high",
                "assigned_agent": "backend_agent_001",
                "story_id": "STORY-001",
                "estimated_hours": 8.0,
                "dependencies": [],
                "artifacts": [],
                "metadata": {
                    "technology": "Python/FastAPI",
                    "complexity": "medium"
                }
            }
        }


class TaskAssignment(BaseModel):
    """Model for task assignment to agents."""
    
    task_id: str = Field(..., description="Task ID")
    agent_id: str = Field(..., description="Agent ID")
    assigned_by: Optional[str] = Field(None, description="Who assigned the task")
    assignment_reason: Optional[str] = Field(None, description="Reason for assignment")
    expected_completion: Optional[datetime] = Field(None, description="Expected completion time")
    instructions: Optional[str] = Field(None, description="Special instructions")
    assigned_at: datetime = Field(default_factory=datetime.now, description="Assignment timestamp")
    
    class Config:
        """Pydantic config."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class TaskProgress(BaseModel):
    """Model for task progress updates."""
    
    task_id: str = Field(..., description="Task ID")
    agent_id: str = Field(..., description="Agent ID")
    status: TaskStatus = Field(..., description="New status")
    progress_percentage: Optional[int] = Field(None, description="Progress percentage (0-100)")
    message: Optional[str] = Field(None, description="Progress message")
    artifacts: List[Dict[str, Any]] = Field(default_factory=list, description="New artifacts")
    blockers: List[str] = Field(default_factory=list, description="Blockers/issues")
    estimated_remaining_hours: Optional[float] = Field(None, description="Estimated remaining hours")
    updated_at: datetime = Field(default_factory=datetime.now, description="Update timestamp")
    
    @validator('progress_percentage')
    def validate_percentage(cls, v):
        """Validate progress percentage."""
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Progress percentage must be between 0 and 100')
        return v
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class TaskCompletion(BaseModel):
    """Model for task completion."""
    
    task_id: str = Field(..., description="Task ID")
    agent_id: str = Field(..., description="Agent ID")
    status: TaskStatus = Field(..., description="Final status (completed or failed)")
    completion_message: Optional[str] = Field(None, description="Completion message")
    artifacts: List[Dict[str, Any]] = Field(default_factory=list, description="Final artifacts")
    quality_score: Optional[int] = Field(None, description="Quality score (1-10)")
    review_notes: Optional[str] = Field(None, description="Review notes")
    actual_hours: Optional[float] = Field(None, description="Actual hours spent")
    completed_at: datetime = Field(default_factory=datetime.now, description="Completion timestamp")
    
    @validator('quality_score')
    def validate_quality_score(cls, v):
        """Validate quality score."""
        if v is not None and (v < 1 or v > 10):
            raise ValueError('Quality score must be between 1 and 10')
        return v
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class TaskDependencyGraph(BaseModel):
    """Model for task dependency graph."""
    
    tasks: List[Task] = Field(..., description="List of tasks")
    dependencies: Dict[str, List[str]] = Field(..., description="Task dependencies")
    critical_path: List[str] = Field(default_factory=list, description="Critical path task IDs")
    
    def get_dependent_tasks(self, task_id: str) -> List[Task]:
        """Get tasks that depend on the given task."""
        dependent_ids = []
        for dep_task_id, deps in self.dependencies.items():
            if task_id in deps:
                dependent_ids.append(dep_task_id)
                
        return [task for task in self.tasks if task.id in dependent_ids]
        
    def get_prerequisite_tasks(self, task_id: str) -> List[Task]:
        """Get prerequisite tasks for the given task."""
        prereq_ids = self.dependencies.get(task_id, [])
        return [task for task in self.tasks if task.id in prereq_ids]