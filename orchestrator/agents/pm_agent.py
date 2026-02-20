"""
Project Manager (PM) Agent.

This agent is responsible for parsing user requirements, creating project plans,
breaking down work into stories/tasks, and coordinating the overall workflow.
"""

import logging
from typing import Dict, Any
from .base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class PMAgent(BaseAgent):
    """Project Manager agent for planning and coordination."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.capabilities = {
            "requirement_analysis": True,
            "project_planning": True,
            "story_creation": True,
            "task_estimation": True,
            "dependency_mapping": True,
            "acceptance_criteria": True
        }
        
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """
        Execute a PM-related task.
        
        Supported task types:
        - analyze_requirements: Parse natural language requirements
        - create_project_plan: Create detailed project plan
        - create_stories: Break down plan into user stories
        - estimate_effort: Provide effort estimates
        """
        task_type = task.get("type", "")
        
        if task_type == "analyze_requirements":
            return await self._analyze_requirements(task)
        elif task_type == "create_project_plan":
            return await self._create_project_plan(task)
        elif task_type == "create_stories":
            return await self._create_stories(task)
        elif task_type == "estimate_effort":
            return await self._estimate_effort(task)
        else:
            return self._format_response(
                {"error": f"Unknown task type: {task_type}"},
                success=False,
                error=f"Unsupported task type: {task_type}"
            )
            
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate that this is a PM-related task."""
        task_type = task.get("type", "").lower()
        pm_keywords = ["plan", "requirement", "story", "estimate", "spec", "project"]
        
        return any(keyword in task_type for keyword in pm_keywords)
        
    async def _analyze_requirements(self, task: Dict[str, Any]) -> AgentResponse:
        """Analyze natural language requirements and extract key information."""
        requirements = task.get("content", "")
        
        # In production, this would call an LLM
        # For now, return a mock analysis
        analysis = {
            "requirements": requirements,
            "extracted_features": [
                "User authentication",
                "Data persistence",
                "Real-time updates",
                "Responsive design"
            ],
            "assumptions": [
                "Web application",
                "Single-page application architecture",
                "Modern browser support"
            ],
            "constraints": [
                "Must work offline",
                "GDPR compliance required"
            ],
            "priority_features": ["User authentication", "Basic CRUD operations"]
        }
        
        return self._format_response({
            "analysis": analysis,
            "next_step": "create_project_plan"
        })
        
    async def _create_project_plan(self, task: Dict[str, Any]) -> AgentResponse:
        """Create a detailed project plan from analyzed requirements."""
        analysis = task.get("analysis", {})
        
        # Mock project plan
        project_plan = {
            "project_name": "User Request Project",
            "epics": [
                {
                    "id": "EPIC-001",
                    "name": "User Authentication",
                    "description": "Secure user authentication and authorization",
                    "priority": "high"
                },
                {
                    "id": "EPIC-002", 
                    "name": "Core Functionality",
                    "description": "Main application features",
                    "priority": "high"
                },
                {
                    "id": "EPIC-003",
                    "name": "Infrastructure",
                    "description": "Deployment and DevOps",
                    "priority": "medium"
                }
            ],
            "timeline": {
                "estimated_weeks": 4,
                "phases": [
                    {"name": "Planning", "duration_days": 2},
                    {"name": "Design", "duration_days": 3},
                    {"name": "Development", "duration_days": 10},
                    {"name": "Testing", "duration_days": 3},
                    {"name": "Deployment", "duration_days": 2}
                ]
            },
            "resource_requirements": {
                "ux_designer": True,
                "frontend_developer": True,
                "backend_developer": True,
                "qa_engineer": True
            }
        }
        
        return self._format_response({
            "project_plan": project_plan,
            "next_step": "create_stories"
        })
        
    async def _create_stories(self, task: Dict[str, Any]) -> AgentResponse:
        """Break down project plan into user stories."""
        project_plan = task.get("project_plan", {})
        
        # Mock stories
        stories = [
            {
                "id": "STORY-001",
                "title": "User registration with email/password",
                "description": "Users can create accounts using email and password",
                "acceptance_criteria": [
                    "Registration form with validation",
                    "Email confirmation flow",
                    "Error handling for duplicate emails",
                    "Password strength requirements"
                ],
                "estimated_points": 5,
                "assigned_agent": "backend",
                "dependencies": []
            },
            {
                "id": "STORY-002",
                "title": "User login and session management",
                "description": "Users can log in and maintain authenticated sessions",
                "acceptance_criteria": [
                    "Login form with validation",
                    "JWT token generation",
                    "Session persistence",
                    "Logout functionality"
                ],
                "estimated_points": 3,
                "assigned_agent": "backend",
                "dependencies": ["STORY-001"]
            },
            {
                "id": "STORY-003",
                "title": "Responsive landing page",
                "description": "Create a responsive landing page for the application",
                "acceptance_criteria": [
                    "Mobile-first responsive design",
                    "Clear call-to-action buttons",
                    "Brand-consistent styling",
                    "Fast loading performance"
                ],
                "estimated_points": 3,
                "assigned_agent": "frontend",
                "dependencies": []
            }
        ]
        
        return self._format_response({
            "stories": stories,
            "total_stories": len(stories),
            "total_points": sum(s.get("estimated_points", 0) for s in stories)
        })
        
    async def _estimate_effort(self, task: Dict[str, Any]) -> AgentResponse:
        """Provide effort estimates for stories or tasks."""
        stories = task.get("stories", [])
        
        # Mock estimation logic
        total_points = sum(story.get("estimated_points", 0) for story in stories)
        
        estimation = {
            "total_stories": len(stories),
            "total_points": total_points,
            "estimated_hours": total_points * 8,  # 8 hours per point
            "estimated_weeks": max(1, total_points / 10),  # 10 points per week
            "risk_assessment": "Medium",
            "recommendations": [
                "Start with high-priority stories",
                "Consider parallel development for independent stories",
                "Allocate buffer for unexpected complexities"
            ]
        }
        
        return self._format_response({"estimation": estimation})