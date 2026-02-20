"""
Task dispatcher for assigning work to specialized agents.

This module handles routing tasks to the appropriate agent based on
skill requirements, availability, and other constraints.
"""

import logging
from typing import Dict, Any, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Types of agents in the system."""
    PM = "project_manager"
    UX = "ux_designer"
    FRONTEND = "frontend_developer"
    BACKEND = "backend_developer"
    QA = "qa_engineer"


class TaskPriority(Enum):
    """Priority levels for tasks."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Dispatcher:
    """Manages assignment of tasks to agents."""
    
    def __init__(self):
        self.agent_pools: Dict[AgentType, List[Any]] = {}
        self.task_queue: List[Dict[str, Any]] = []
        self.assigned_tasks: Dict[str, Dict[str, Any]] = {}
        
    def register_agent(self, agent_type: AgentType, agent: Any):
        """Register an agent of a specific type."""
        if agent_type not in self.agent_pools:
            self.agent_pools[agent_type] = []
        
        self.agent_pools[agent_type].append(agent)
        logger.info(f"Registered {agent_type.value} agent: {agent}")
        
    def submit_task(self, task: Dict[str, Any]) -> str:
        """
        Submit a task for dispatching.
        
        Args:
            task: Task dictionary with required fields
            
        Returns:
            Task ID
        """
        task_id = task.get("id", "unknown")
        self.task_queue.append(task)
        logger.info(f"Task submitted to queue: {task_id}")
        
        # Try to dispatch immediately
        self._dispatch_next()
        
        return task_id
        
    def _dispatch_next(self):
        """Attempt to dispatch the next task in the queue."""
        if not self.task_queue:
            return
            
        # Simple round-robin dispatch for now
        # In production, would consider agent availability, load, etc.
        for task in self.task_queue[:]:  # Iterate over copy
            agent_type = self._determine_agent_type(task)
            
            if agent_type and agent_type in self.agent_pools and self.agent_pools[agent_type]:
                agent = self.agent_pools[agent_type][0]  # First available
                if self._assign_task_to_agent(task, agent):
                    self.task_queue.remove(task)
                    logger.info(f"Dispatched task {task.get('id')} to {agent_type.value}")
                    break
                    
    def _determine_agent_type(self, task: Dict[str, Any]) -> Optional[AgentType]:
        """Determine which agent type should handle this task."""
        task_type = task.get("type", "").lower()
        
        if "plan" in task_type or "spec" in task_type:
            return AgentType.PM
        elif "design" in task_type or "ux" in task_type or "ui" in task_type:
            return AgentType.UX
        elif "frontend" in task_type or "react" in task_type or "ui" in task_type:
            return AgentType.FRONTEND
        elif "backend" in task_type or "api" in task_type or "database" in task_type:
            return AgentType.BACKEND
        elif "test" in task_type or "qa" in task_type or "review" in task_type:
            return AgentType.QA
        else:
            logger.warning(f"Could not determine agent type for task: {task_type}")
            return None
            
    def _assign_task_to_agent(self, task: Dict[str, Any], agent: Any) -> bool:
        """Assign a task to a specific agent."""
        try:
            # This would call the agent's execute method
            # For now, just track the assignment
            task_id = task.get("id")
            self.assigned_tasks[task_id] = {
                "task": task,
                "agent": agent,
                "assigned_at": logging.time.time(),
                "status": "assigned"
            }
            return True
        except Exception as e:
            logger.error(f"Failed to assign task {task.get('id')}: {e}")
            return False
            
    def get_agent_status(self, agent_type: AgentType) -> Dict[str, Any]:
        """Get status of all agents of a given type."""
        agents = self.agent_pools.get(agent_type, [])
        return {
            "type": agent_type.value,
            "count": len(agents),
            "available": len(agents),  # Simplified
            "busy": 0
        }
        
    def get_queue_status(self) -> Dict[str, Any]:
        """Get current status of the task queue."""
        return {
            "pending_tasks": len(self.task_queue),
            "assigned_tasks": len(self.assigned_tasks),
            "queue": [t.get("id") for t in self.task_queue[:10]]  # First 10
        }