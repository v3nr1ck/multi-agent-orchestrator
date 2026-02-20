"""
Base agent class defining the interface for all specialized agents.

All agents in the system should inherit from this base class and implement
the required methods.
"""

import abc
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class AgentConfig:
    """Configuration for an agent."""
    agent_type: str
    model: str
    temperature: float = 0.7
    max_tokens: int = 4000
    system_prompt: Optional[str] = None
    capabilities: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = {}


@dataclass  
class AgentResponse:
    """Standardized response from an agent."""
    success: bool
    content: Dict[str, Any]
    error: Optional[str] = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseAgent(abc.ABC):
    """Abstract base class for all agents."""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.name = f"{config.agent_type}_agent"
        self.logger = logging.getLogger(f"agent.{self.name}")
        
    @abc.abstractmethod
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """
        Execute a task.
        
        Args:
            task: Dictionary containing task details
            
        Returns:
            AgentResponse with results
        """
        pass
        
    @abc.abstractmethod
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """
        Validate that this agent can handle the given task.
        
        Args:
            task: Task to validate
            
        Returns:
            True if agent can handle the task
        """
        pass
        
    def get_capabilities(self) -> Dict[str, Any]:
        """Get the capabilities of this agent."""
        return self.config.capabilities.copy()
        
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the agent."""
        return {
            "name": self.name,
            "type": self.config.agent_type,
            "model": self.config.model,
            "ready": True,
            "capabilities": self.get_capabilities()
        }
        
    async def health_check(self) -> bool:
        """Perform a health check on the agent."""
        try:
            # Simple health check - try to generate a trivial response
            test_task = {"type": "health_check", "content": "ping"}
            response = await self.execute(test_task)
            return response.success
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
            
    def _format_response(self, content: Dict[str, Any], 
                        success: bool = True, 
                        error: Optional[str] = None) -> AgentResponse:
        """Helper to format a standardized response."""
        return AgentResponse(
            success=success,
            content=content,
            error=error,
            metadata={"agent": self.name}
        )


class MockAgent(BaseAgent):
    """Mock agent for testing and development."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """Mock execution that returns a canned response."""
        self.logger.info(f"Mock executing task: {task.get('type', 'unknown')}")
        
        # Simulate processing time
        import asyncio
        await asyncio.sleep(0.1)
        
        response_content = {
            "task_id": task.get("id", "unknown"),
            "result": f"Mock result for {task.get('type')} task",
            "artifacts": [
                {"type": "code", "content": "# Mock code\nprint('Hello World')"},
                {"type": "documentation", "content": "Mock documentation"}
            ],
            "status": "completed"
        }
        
        return self._format_response(response_content)
        
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Mock validation - accepts all tasks."""
        return True