"""
State management for the orchestrator.

This module manages persistent state for tasks, projects, and agent interactions.
Supports both in-memory and persistent storage backends.
"""

import json
import logging
import sqlite3
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Status of a task in the system."""
    RECEIVED = "received"
    PLANNING = "planning"
    PLANNED = "planned"
    VALIDATING = "validating"
    VALIDATED = "validated"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StateManager:
    """Manages persistent state for the orchestrator."""
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize the state manager.
        
        Args:
            storage_path: Path to SQLite database file. If None, uses in-memory.
        """
        self.storage_path = storage_path
        self.conn = None
        self._init_database()
        
    def _init_database(self):
        """Initialize the database schema."""
        if self.storage_path:
            db_path = Path(self.storage_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = sqlite3.connect(self.storage_path)
        else:
            self.conn = sqlite3.connect(":memory:")
            
        cursor = self.conn.cursor()
        
        # Create tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                project_id TEXT,
                request TEXT,
                source TEXT,
                status TEXT,
                current_phase TEXT,
                assigned_agent TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                completed_at TIMESTAMP,
                metadata TEXT
            )
        """)
        
        # Create projects table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT,
                description TEXT,
                status TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        """)
        
        # Create agents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agents (
                id TEXT PRIMARY KEY,
                agent_type TEXT,
                model TEXT,
                status TEXT,
                last_active TIMESTAMP,
                capabilities TEXT
            )
        """)
        
        # Create messages table (for audit trail)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                task_id TEXT,
                sender TEXT,
                recipient TEXT,
                message_type TEXT,
                content TEXT,
                timestamp TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks (id)
            )
        """)
        
        self.conn.commit()
        logger.info("Database initialized")
        
    def create_task(self, task_data: Dict[str, Any]) -> str:
        """
        Create a new task in the database.
        
        Args:
            task_data: Dictionary containing task information
            
        Returns:
            Task ID
        """
        task_id = task_data.get("id")
        if not task_id:
            raise ValueError("Task data must contain an 'id' field")
            
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO tasks 
            (id, project_id, request, source, status, current_phase, 
             assigned_agent, created_at, updated_at, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            task_id,
            task_data.get("project_id"),
            task_data.get("request"),
            task_data.get("source", "unknown"),
            task_data.get("status", TaskStatus.RECEIVED.value),
            task_data.get("current_phase", "planning"),
            task_data.get("assigned_agent"),
            datetime.now(),
            datetime.now(),
            json.dumps(task_data.get("metadata", {}))
        ))
        
        self.conn.commit()
        logger.info(f"Task created: {task_id}")
        return task_id
        
    def update_task_status(self, task_id: str, status: TaskStatus, 
                          phase: Optional[str] = None) -> bool:
        """
        Update the status of a task.
        
        Args:
            task_id: ID of the task to update
            status: New status
            phase: Optional new phase
            
        Returns:
            True if successful
        """
        cursor = self.conn.cursor()
        
        update_fields = ["status = ?", "updated_at = ?"]
        params = [status.value, datetime.now()]
        
        if phase:
            update_fields.append("current_phase = ?")
            params.append(phase)
            
        params.append(task_id)
        
        cursor.execute(f"""
            UPDATE tasks 
            SET {', '.join(update_fields)}
            WHERE id = ?
        """, params)
        
        self.conn.commit()
        updated = cursor.rowcount > 0
        
        if updated:
            logger.info(f"Task {task_id} status updated to {status.value}")
        else:
            logger.warning(f"Task {task_id} not found for status update")
            
        return updated
        
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a task by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        
        if not row:
            return None
            
        # Convert row to dictionary
        columns = [desc[0] for desc in cursor.description]
        task = dict(zip(columns, row))
        
        # Parse metadata JSON
        if task.get("metadata"):
            try:
                task["metadata"] = json.loads(task["metadata"])
            except json.JSONDecodeError:
                task["metadata"] = {}
                
        return task
        
    def get_tasks_by_status(self, status: TaskStatus, 
                           limit: int = 100) -> List[Dict[str, Any]]:
        """Get all tasks with a given status."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM tasks 
            WHERE status = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (status.value, limit))
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        tasks = []
        for row in rows:
            task = dict(zip(columns, row))
            if task.get("metadata"):
                try:
                    task["metadata"] = json.loads(task["metadata"])
                except json.JSONDecodeError:
                    task["metadata"] = {}
            tasks.append(task)
            
        return tasks
        
    def log_message(self, message_data: Dict[str, Any]) -> str:
        """
        Log a message for audit trail.
        
        Args:
            message_data: Dictionary containing message information
            
        Returns:
            Message ID
        """
        message_id = message_data.get("id")
        if not message_id:
            raise ValueError("Message data must contain an 'id' field")
            
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO messages 
            (id, task_id, sender, recipient, message_type, content, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            message_id,
            message_data.get("task_id"),
            message_data.get("sender"),
            message_data.get("recipient"),
            message_data.get("message_type"),
            json.dumps(message_data.get("content", {})),
            datetime.now()
        ))
        
        self.conn.commit()
        return message_id
        
    def close(self):
        """Close the database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")