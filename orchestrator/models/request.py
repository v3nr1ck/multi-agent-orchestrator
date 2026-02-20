"""
Request models for user inputs and agent communications.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, validator


class RequestSource(Enum):
    """Source of a user request."""
    SLACK = "slack"
    DESKTOP = "desktop"
    WEB = "web"
    API = "api"
    CLI = "cli"


class RequestPriority(Enum):
    """Priority of a request."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class UserRequest(BaseModel):
    """Model for user requests."""
    
    id: str = Field(..., description="Unique request ID")
    content: str = Field(..., description="Natural language request content")
    source: RequestSource = Field(default=RequestSource.SLACK, description="Source of the request")
    user_id: Optional[str] = Field(None, description="User ID if available")
    channel: Optional[str] = Field(None, description="Channel/thread ID for responses")
    priority: RequestPriority = Field(default=RequestPriority.MEDIUM, description="Request priority")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    
    @validator('id')
    def validate_id(cls, v):
        """Validate ID format."""
        if not v or len(v) < 3:
            raise ValueError('ID must be at least 3 characters')
        return v
        
    @validator('content')
    def validate_content(cls, v):
        """Validate content is not empty."""
        if not v or not v.strip():
            raise ValueError('Content cannot be empty')
        return v.strip()
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AgentRequest(BaseModel):
    """Model for requests between agents."""
    
    message_id: str = Field(..., description="Unique message ID")
    sender: str = Field(..., description="Sender agent ID")
    recipient: str = Field(..., description="Recipient agent ID")
    message_type: str = Field(..., description="Type of message (request, response, notification)")
    content: Dict[str, Any] = Field(..., description="Message content")
    context: Dict[str, Any] = Field(default_factory=dict, description="Context information")
    priority: RequestPriority = Field(default=RequestPriority.MEDIUM, description="Message priority")
    requires_response: bool = Field(default=True, description="Whether a response is required")
    response_deadline: Optional[datetime] = Field(None, description="Deadline for response")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    
    class Config:
        """Pydantic config."""
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ValidationRequest(BaseModel):
    """Model for validation requests (user approval)."""
    
    request_id: str = Field(..., description="Original request ID")
    validation_type: str = Field(..., description="Type of validation (plan, spec, etc.)")
    content: Dict[str, Any] = Field(..., description="Content to validate")
    options: List[Dict[str, Any]] = Field(default_factory=list, description="Validation options")
    instructions: Optional[str] = Field(None, description="Validation instructions")
    timeout_seconds: int = Field(default=3600, description="Timeout in seconds")
    
    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "request_id": "req_123",
                "validation_type": "project_plan",
                "content": {
                    "project_name": "Todo App",
                    "epics": ["Authentication", "Todo Management"]
                },
                "options": [
                    {"label": "Approve", "value": "approve"},
                    {"label": "Request Changes", "value": "changes"},
                    {"label": "Reject", "value": "reject"}
                ],
                "instructions": "Please review the project plan and provide feedback.",
                "timeout_seconds": 3600
            }
        }


class BatchRequest(BaseModel):
    """Model for batch processing requests."""
    
    batch_id: str = Field(..., description="Batch ID")
    requests: List[UserRequest] = Field(..., description="List of requests")
    processing_mode: str = Field(default="sequential", description="Processing mode (sequential, parallel)")
    batch_metadata: Dict[str, Any] = Field(default_factory=dict, description="Batch metadata")
    
    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "batch_id": "batch_001",
                "requests": [
                    {
                        "id": "req_001",
                        "content": "Create login page",
                        "source": "slack",
                        "priority": "high"
                    },
                    {
                        "id": "req_002", 
                        "content": "Design dashboard",
                        "source": "slack",
                        "priority": "medium"
                    }
                ],
                "processing_mode": "parallel",
                "batch_metadata": {
                    "project": "Web App",
                    "owner": "team@example.com"
                }
            }
        }