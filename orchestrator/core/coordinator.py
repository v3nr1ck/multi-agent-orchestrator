"""
Central coordinator for the multi-agent orchestrator.

This module manages the overall workflow, routing requests between agents,
tracking task state, and ensuring proper sequencing of operations.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from uuid import uuid4

logger = logging.getLogger(__name__)


class Coordinator:
    """Main coordination engine for the multi-agent system."""
    
    def __init__(self):
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.agent_registry: Dict[str, Any] = {}
        self.message_queue = asyncio.Queue()
        
    async def start(self):
        """Start the coordinator and begin processing messages."""
        logger.info("Starting coordinator")
        # Start background tasks
        asyncio.create_task(self._process_messages())
        
    async def stop(self):
        """Gracefully stop the coordinator."""
        logger.info("Stopping coordinator")
        # Cleanup logic here
        
    async def submit_request(self, user_request: str, source: str = "slack") -> str:
        """
        Submit a new user request to the system.
        
        Args:
            user_request: Natural language request from user
            source: Source of the request (slack, desktop, etc.)
            
        Returns:
            Task ID for tracking
        """
        task_id = str(uuid4())
        
        self.active_tasks[task_id] = {
            "id": task_id,
            "request": user_request,
            "source": source,
            "status": "received",
            "created_at": asyncio.get_event_loop().time(),
            "current_phase": "planning"
        }
        
        logger.info(f"New request submitted: {task_id}")
        
        # Queue for processing by PM agent
        await self.message_queue.put({
            "type": "new_request",
            "task_id": task_id,
            "content": user_request
        })
        
        return task_id
    
    async def _process_messages(self):
        """Background task to process messages from the queue."""
        while True:
            try:
                message = await self.message_queue.get()
                await self._handle_message(message)
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                
    async def _handle_message(self, message: Dict[str, Any]):
        """Handle a single message from the queue."""
        message_type = message.get("type")
        
        if message_type == "new_request":
            await self._handle_new_request(message)
        elif message_type == "plan_complete":
            await self._handle_plan_complete(message)
        elif message_type == "task_complete":
            await self._handle_task_complete(message)
        else:
            logger.warning(f"Unknown message type: {message_type}")
            
    async def _handle_new_request(self, message: Dict[str, Any]):
        """Handle a new user request."""
        task_id = message.get("task_id")
        content = message.get("content")
        
        logger.info(f"Processing new request {task_id}")
        
        # Update task status
        if task_id in self.active_tasks:
            self.active_tasks[task_id]["status"] = "planning"
            
        # Here we would invoke the PM agent
        # For now, just log
        logger.info(f"Would invoke PM agent for request: {content[:50]}...")
        
    async def _handle_plan_complete(self, message: Dict[str, Any]):
        """Handle completion of planning phase."""
        pass
        
    async def _handle_task_complete(self, message: Dict[str, Any]):
        """Handle completion of a development task."""
        pass
        
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get the current status of a task."""
        return self.active_tasks.get(task_id)