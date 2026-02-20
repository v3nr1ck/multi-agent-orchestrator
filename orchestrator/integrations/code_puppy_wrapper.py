"""
Wrapper for code_puppy agent system.

This module provides an interface to interact with code_puppy agents,
handling command execution, response parsing, and error handling.
"""

import logging
import subprocess
import json
import asyncio
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)


class CodePuppyError(Exception):
    """Exception raised for code_puppy related errors."""
    pass


class CodePuppyWrapper:
    """Wrapper for interacting with code_puppy agents."""
    
    def __init__(self, code_puppy_path: Optional[str] = None):
        """
        Initialize code_puppy wrapper.
        
        Args:
            code_puppy_path: Path to code_puppy executable or directory.
                            If None, assumes code_puppy is in PATH.
        """
        self.code_puppy_path = code_puppy_path
        self.agent_configs: Dict[str, Dict[str, Any]] = {}
        
    async def execute_agent_command(self, agent_type: str, 
                                   command: str, 
                                   args: List[str] = None,
                                   input_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a code_puppy agent command.
        
        Args:
            agent_type: Type of agent (e.g., "pm", "frontend", "backend")
            command: Command to execute
            args: Additional arguments
            input_data: Input data for the agent
            
        Returns:
            Agent response as dictionary
        """
        args = args or []
        
        # Build command
        cmd = ["code_puppy", agent_type, command] + args
        
        if self.code_puppy_path:
            # Use absolute path
            cmd[0] = str(Path(self.code_puppy_path) / "code_puppy")
            
        logger.info(f"Executing code_puppy command: {' '.join(cmd)}")
        
        try:
            # Prepare input
            input_json = None
            if input_data:
                input_json = json.dumps(input_data)
                
            # Execute command
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE if input_json else None,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate(
                input=input_json.encode() if input_json else None
            )
            
            # Check return code
            if process.returncode != 0:
                error_msg = stderr.decode('utf-8', errors='ignore')
                logger.error(f"code_puppy command failed: {error_msg}")
                raise CodePuppyError(f"Command failed with exit code {process.returncode}: {error_msg}")
                
            # Parse output
            output = stdout.decode('utf-8', errors='ignore')
            
            try:
                # Try to parse as JSON
                result = json.loads(output)
            except json.JSONDecodeError:
                # If not JSON, treat as plain text
                result = {"output": output.strip()}
                
            logger.info(f"code_puppy command succeeded")
            return result
            
        except FileNotFoundError:
            logger.error("code_puppy not found in PATH")
            raise CodePuppyError("code_puppy executable not found. Make sure it's installed and in PATH.")
        except Exception as e:
            logger.error(f"Error executing code_puppy command: {e}")
            raise CodePuppyError(f"Execution error: {e}")
            
    async def invoke_pm_agent(self, request: str, 
                             task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Invoke the Project Manager agent.
        
        Args:
            request: Natural language request
            task_id: Optional task ID for tracking
            
        Returns:
            PM agent response
        """
        input_data = {
            "request": request,
            "task_id": task_id,
            "timestamp": asyncio.get_event_loop().time()
        }
        
        return await self.execute_agent_command(
            agent_type="pm",
            command="analyze",
            input_data=input_data
        )
        
    async def invoke_ux_agent(self, requirements: Dict[str, Any],
                             task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Invoke the UX Designer agent.
        
        Args:
            requirements: Design requirements
            task_id: Optional task ID for tracking
            
        Returns:
            UX agent response
        """
        input_data = {
            "requirements": requirements,
            "task_id": task_id,
            "type": "design_wireframes"
        }
        
        return await self.execute_agent_command(
            agent_type="ux",
            command="design",
            input_data=input_data
        )
        
    async def invoke_frontend_agent(self, specifications: Dict[str, Any],
                                   task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Invoke the Frontend Developer agent.
        
        Args:
            specifications: Frontend specifications
            task_id: Optional task ID for tracking
            
        Returns:
            Frontend agent response
        """
        input_data = {
            "specifications": specifications,
            "task_id": task_id,
            "type": "implement_component"
        }
        
        return await self.execute_agent_command(
            agent_type="frontend",
            command="develop",
            input_data=input_data
        )
        
    async def invoke_backend_agent(self, specifications: Dict[str, Any],
                                  task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Invoke the Backend Developer agent.
        
        Args:
            specifications: Backend specifications
            task_id: Optional task ID for tracking
            
        Returns:
            Backend agent response
        """
        input_data = {
            "specifications": specifications,
            "task_id": task_id,
            "type": "implement_endpoint"
        }
        
        return await self.execute_agent_command(
            agent_type="backend",
            command="develop",
            input_data=input_data
        )
        
    async def invoke_qa_agent(self, artifact: Dict[str, Any],
                             task_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Invoke the QA agent.
        
        Args:
            artifact: Artifact to test/review
            task_id: Optional task ID for tracking
            
        Returns:
            QA agent response
        """
        input_data = {
            "artifact": artifact,
            "task_id": task_id,
            "type": "review_code"
        }
        
        return await self.execute_agent_command(
            agent_type="qa",
            command="test",
            input_data=input_data
        )
        
    async def list_available_agents(self) -> List[Dict[str, Any]]:
        """
        List available code_puppy agents.
        
        Returns:
            List of agent information
        """
        try:
            result = await self.execute_agent_command(
                agent_type="",
                command="list-agents"
            )
            return result.get("agents", [])
        except CodePuppyError:
            # If command fails, return default list
            return [
                {"name": "pm", "description": "Project Manager agent"},
                {"name": "ux", "description": "UX Designer agent"},
                {"name": "frontend", "description": "Frontend Developer agent"},
                {"name": "backend", "description": "Backend Developer agent"},
                {"name": "qa", "description": "QA Engineer agent"}
            ]
            
    async def get_agent_capabilities(self, agent_type: str) -> Dict[str, Any]:
        """
        Get capabilities of a specific agent.
        
        Args:
            agent_type: Type of agent
            
        Returns:
            Agent capabilities
        """
        try:
            return await self.execute_agent_command(
                agent_type=agent_type,
                command="capabilities"
            )
        except CodePuppyError:
            # Return default capabilities
            default_capabilities = {
                "pm": {
                    "capabilities": ["requirement_analysis", "project_planning", "story_creation"],
                    "models": ["gpt-4", "claude-3", "gemini-pro"]
                },
                "ux": {
                    "capabilities": ["wireframing", "user_flows", "design_systems"],
                    "models": ["dall-e", "midjourney", "claude-3"]
                },
                "frontend": {
                    "capabilities": ["react_development", "css_styling", "api_integration"],
                    "models": ["gpt-4", "claude-3", "deepseek-coder"]
                },
                "backend": {
                    "capabilities": ["api_design", "database_design", "authentication"],
                    "models": ["gpt-4", "claude-3", "codellama"]
                },
                "qa": {
                    "capabilities": ["test_generation", "code_review", "bug_reporting"],
                    "models": ["gpt-4", "claude-3", "mixtral"]
                }
            }
            
            return default_capabilities.get(agent_type, {})
            
    async def health_check(self) -> bool:
        """
        Perform health check on code_puppy.
        
        Returns:
            True if healthy
        """
        try:
            result = await self.execute_agent_command(
                agent_type="",
                command="health"
            )
            return result.get("status") == "healthy"
        except CodePuppyError as e:
            logger.warning(f"code_puppy health check failed: {e}")
            return False
            
    def configure_agent(self, agent_type: str, config: Dict[str, Any]):
        """
        Configure an agent.
        
        Args:
            agent_type: Type of agent
            config: Configuration dictionary
        """
        self.agent_configs[agent_type] = config
        logger.info(f"Configured agent {agent_type}")
        
    async def batch_execute(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Execute multiple agent tasks in parallel.
        
        Args:
            tasks: List of task dictionaries
            
        Returns:
            List of results
        """
        # Group tasks by agent type for efficiency
        tasks_by_agent = {}
        for task in tasks:
            agent_type = task.get("agent_type")
            if agent_type not in tasks_by_agent:
                tasks_by_agent[agent_type] = []
            tasks_by_agent[agent_type].append(task)
            
        # Execute tasks in parallel
        results = []
        for agent_type, agent_tasks in tasks_by_agent.items():
            # In production, would execute in parallel
            # For now, execute sequentially
            for task in agent_tasks:
                try:
                    result = await self.execute_agent_command(
                        agent_type=agent_type,
                        command=task.get("command", "execute"),
                        input_data=task.get("input", {})
                    )
                    results.append({
                        "task_id": task.get("task_id"),
                        "agent_type": agent_type,
                        "success": True,
                        "result": result
                    })
                except CodePuppyError as e:
                    results.append({
                        "task_id": task.get("task_id"),
                        "agent_type": agent_type,
                        "success": False,
                        "error": str(e)
                    })
                    
        return results