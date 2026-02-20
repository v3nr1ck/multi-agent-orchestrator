"""
Plan models for project planning and task breakdown.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, validator


class PlanStatus(Enum):
    """Status of a plan."""
    DRAFT = "draft"
    PENDING_VALIDATION = "pending_validation"
    VALIDATED = "validated"
    REJECTED = "rejected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Epic(BaseModel):
    """Model for an epic (large feature)."""
    
    id: str = Field(..., description="Epic ID")
    name: str = Field(..., description="Epic name")
    description: str = Field(..., description="Epic description")
    priority: str = Field(default="medium", description="Priority (high, medium, low)")
    estimated_points: Optional[int] = Field(None, description="Estimated story points")
    dependencies: List[str] = Field(default_factory=list, description="Dependent epic IDs")
    status: str = Field(default="planned", description="Current status")
    
    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "id": "EPIC-001",
                "name": "User Authentication",
                "description": "Secure user authentication and authorization",
                "priority": "high",
                "estimated_points": 20,
                "dependencies": [],
                "status": "planned"
            }
        }


class Story(BaseModel):
    """Model for a user story."""
    
    id: str = Field(..., description="Story ID")
    title: str = Field(..., description="Story title")
    description: str = Field(..., description="Story description")
    acceptance_criteria: List[str] = Field(default_factory=list, description="Acceptance criteria")
    estimated_points: int = Field(default=3, description="Estimated story points (1-13)")
    assigned_agent: Optional[str] = Field(None, description="Assigned agent type")
    dependencies: List[str] = Field(default_factory=list, description="Dependent story IDs")
    epic_id: Optional[str] = Field(None, description="Parent epic ID")
    priority: str = Field(default="medium", description="Priority (high, medium, low)")
    
    @validator('estimated_points')
    def validate_points(cls, v):
        """Validate story points are within Fibonacci-like range."""
        valid_points = [1, 2, 3, 5, 8, 13]
        if v not in valid_points:
            raise ValueError(f'Story points must be one of {valid_points}')
        return v
        
    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "id": "STORY-001",
                "title": "User registration with email/password",
                "description": "Users can create accounts using email and password",
                "acceptance_criteria": [
                    "Registration form with validation",
                    "Email confirmation flow",
                    "Error handling for duplicate emails"
                ],
                "estimated_points": 5,
                "assigned_agent": "backend",
                "dependencies": [],
                "epic_id": "EPIC-001",
                "priority": "high"
            }
        }


class ProjectPlan(BaseModel):
    """Model for a complete project plan."""
    
    id: str = Field(..., description="Plan ID")
    request_id: str = Field(..., description="Original request ID")
    project_name: str = Field(..., description="Project name")
    description: str = Field(..., description="Project description")
    epics: List[Epic] = Field(default_factory=list, description="List of epics")
    stories: List[Story] = Field(default_factory=list, description="List of stories")
    timeline: Dict[str, Any] = Field(default_factory=dict, description="Timeline estimates")
    resource_requirements: Dict[str, Any] = Field(default_factory=dict, description="Resource requirements")
    assumptions: List[str] = Field(default_factory=list, description="Project assumptions")
    constraints: List[str] = Field(default_factory=list, description="Project constraints")
    risks: List[Dict[str, Any]] = Field(default_factory=list, description="Identified risks")
    status: PlanStatus = Field(default=PlanStatus.DRAFT, description="Plan status")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    
    @property
    def total_points(self) -> int:
        """Calculate total story points."""
        return sum(story.estimated_points for story in self.stories)
        
    @property
    def estimated_weeks(self) -> float:
        """Calculate estimated weeks (assuming 10 points per week)."""
        return max(1.0, self.total_points / 10.0)
        
    def get_stories_by_agent(self, agent_type: str) -> List[Story]:
        """Get stories assigned to a specific agent."""
        return [story for story in self.stories if story.assigned_agent == agent_type]
        
    def get_stories_by_epic(self, epic_id: str) -> List[Story]:
        """Get stories belonging to a specific epic."""
        return [story for story in self.stories if story.epic_id == epic_id]
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        schema_extra = {
            "example": {
                "id": "plan_123",
                "request_id": "req_456",
                "project_name": "Todo Application",
                "description": "A modern todo application with real-time sync",
                "epics": [
                    {
                        "id": "EPIC-001",
                        "name": "User Authentication",
                        "description": "Secure user authentication",
                        "priority": "high"
                    }
                ],
                "stories": [
                    {
                        "id": "STORY-001",
                        "title": "User registration",
                        "description": "Users can register with email",
                        "estimated_points": 5,
                        "assigned_agent": "backend"
                    }
                ],
                "timeline": {
                    "estimated_weeks": 4,
                    "phases": ["Planning", "Development", "Testing"]
                },
                "status": "draft"
            }
        }


class ValidationResult(BaseModel):
    """Model for plan validation results."""
    
    plan_id: str = Field(..., description="Plan ID")
    validated_by: Optional[str] = Field(None, description="User/agent who validated")
    decision: str = Field(..., description="Validation decision (approve, reject, changes)")
    feedback: Optional[str] = Field(None, description="Validation feedback")
    changes_requested: List[Dict[str, Any]] = Field(default_factory=list, description="Requested changes")
    validated_at: datetime = Field(default_factory=datetime.now, description="Validation timestamp")
    
    class Config:
        """Pydantic config."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ExecutionPlan(BaseModel):
    """Model for execution plan (ordered tasks)."""
    
    id: str = Field(..., description="Execution plan ID")
    plan_id: str = Field(..., description="Project plan ID")
    tasks: List[Dict[str, Any]] = Field(default_factory=list, description="Ordered execution tasks")
    dependencies: Dict[str, List[str]] = Field(default_factory=dict, description="Task dependencies")
    critical_path: List[str] = Field(default_factory=list, description="Critical path task IDs")
    estimated_start: Optional[datetime] = Field(None, description="Estimated start time")
    estimated_end: Optional[datetime] = Field(None, description="Estimated end time")
    actual_start: Optional[datetime] = Field(None, description="Actual start time")
    actual_end: Optional[datetime] = Field(None, description="Actual end time")
    
    class Config:
        """Pydantic config."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }