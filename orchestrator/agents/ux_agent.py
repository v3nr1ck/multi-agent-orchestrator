"""
UX Designer Agent.

This agent is responsible for user experience design, wireframing,
user journey mapping, and UI component design.
"""

import logging
from typing import Dict, Any
from .base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class UXAgent(BaseAgent):
    """UX Designer agent for user experience and interface design."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.capabilities = {
            "user_research": True,
            "wireframing": True,
            "prototyping": True,
            "user_flows": True,
            "ui_design": True,
            "design_systems": True,
            "accessibility": True
        }
        
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """Execute a UX design task."""
        task_type = task.get("type", "")
        
        if task_type == "create_wireframes":
            return await self._create_wireframes(task)
        elif task_type == "design_user_flow":
            return await self._design_user_flow(task)
        elif task_type == "create_design_system":
            return await self._create_design_system(task)
        elif task_type == "generate_ui_components":
            return await self._generate_ui_components(task)
        else:
            return self._format_response(
                {"error": f"Unknown task type: {task_type}"},
                success=False,
                error=f"Unsupported task type: {task_type}"
            )
            
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate that this is a UX-related task."""
        task_type = task.get("type", "").lower()
        ux_keywords = ["design", "ux", "ui", "wireframe", "prototype", "user", "flow"]
        
        return any(keyword in task_type for keyword in ux_keywords)
        
    async def _create_wireframes(self, task: Dict[str, Any]) -> AgentResponse:
        """Create wireframes for the application."""
        requirements = task.get("requirements", {})
        
        # Mock wireframes
        wireframes = {
            "pages": [
                {
                    "name": "Landing Page",
                    "description": "Main entry point for the application",
                    "components": [
                        "Hero section with call-to-action",
                        "Feature highlights",
                        "Testimonial section",
                        "Footer with navigation"
                    ],
                    "wireframe_url": "mock://wireframes/landing.png"
                },
                {
                    "name": "Dashboard",
                    "description": "User dashboard after login",
                    "components": [
                        "Sidebar navigation",
                        "Main content area",
                        "User profile widget",
                        "Recent activity feed",
                        "Quick action buttons"
                    ],
                    "wireframe_url": "mock://wireframes/dashboard.png"
                },
                {
                    "name": "Settings Page",
                    "description": "User settings and preferences",
                    "components": [
                        "Tabbed navigation",
                        "Profile settings form",
                        "Notification preferences",
                        "Account security options"
                    ],
                    "wireframe_url": "mock://wireframes/settings.png"
                }
            ],
            "design_notes": [
                "Mobile-first responsive design",
                "Consistent spacing using 8px grid",
                "Accessible color contrast ratios",
                "Clear visual hierarchy"
            ]
        }
        
        return self._format_response({"wireframes": wireframes})
        
    async def _design_user_flow(self, task: Dict[str, Any]) -> AgentResponse:
        """Design user flows for key interactions."""
        use_cases = task.get("use_cases", [])
        
        # Mock user flows
        user_flows = {
            "registration_flow": {
                "steps": [
                    "Land on registration page",
                    "Fill registration form",
                    "Submit form",
                    "Receive confirmation email",
                    "Click confirmation link",
                    "Redirect to dashboard"
                ],
                "exit_points": ["Cancel registration", "Email already exists"]
            },
            "login_flow": {
                "steps": [
                    "Navigate to login page",
                    "Enter credentials",
                    "Submit form",
                    "Authentication check",
                    "Redirect to dashboard"
                ],
                "error_paths": ["Invalid credentials", "Account locked"]
            },
            "main_workflow": {
                "steps": [
                    "Access dashboard",
                    "Create new item",
                    "Edit existing item",
                    "Delete item",
                    "View item details"
                ],
                "alternative_paths": ["Search items", "Filter items", "Sort items"]
            }
        }
        
        return self._format_response({"user_flows": user_flows})
        
    async def _create_design_system(self, task: Dict[str, Any]) -> AgentResponse:
        """Create a design system with components and guidelines."""
        brand_info = task.get("brand", {})
        
        # Mock design system
        design_system = {
            "colors": {
                "primary": "#3b82f6",
                "secondary": "#10b981",
                "accent": "#8b5cf6",
                "background": "#ffffff",
                "surface": "#f8fafc",
                "error": "#ef4444",
                "warning": "#f59e0b",
                "success": "#10b981",
                "text": {
                    "primary": "#1e293b",
                    "secondary": "#64748b",
                    "disabled": "#94a3b8"
                }
            },
            "typography": {
                "font_family": "'Inter', -apple-system, sans-serif",
                "scale": {
                    "h1": {"size": "2.5rem", "weight": "700", "line_height": "1.2"},
                    "h2": {"size": "2rem", "weight": "600", "line_height": "1.3"},
                    "h3": {"size": "1.5rem", "weight": "600", "line_height": "1.4"},
                    "body": {"size": "1rem", "weight": "400", "line_height": "1.5"},
                    "small": {"size": "0.875rem", "weight": "400", "line_height": "1.6"}
                }
            },
            "spacing": {
                "unit": "8px",
                "scale": [0, 4, 8, 16, 24, 32, 40, 48, 64, 80, 96]
            },
            "components": [
                {
                    "name": "Button",
                    "variants": ["primary", "secondary", "outline", "ghost"],
                    "states": ["default", "hover", "active", "disabled"],
                    "specs": "Button component specifications"
                },
                {
                    "name": "Input",
                    "variants": ["default", "filled", "outline"],
                    "states": ["default", "focus", "error", "disabled"],
                    "specs": "Input field specifications"
                },
                {
                    "name": "Card",
                    "variants": ["default", "elevated", "outline"],
                    "specs": "Card component specifications"
                }
            ]
        }
        
        return self._format_response({"design_system": design_system})
        
    async def _generate_ui_components(self, task: Dict[str, Any]) -> AgentResponse:
        """Generate UI component code from design specifications."""
        component_spec = task.get("component", {})
        
        # Mock component generation
        component_name = component_spec.get("name", "Button")
        
        components = {
            "react_component": f"""
import React from 'react';
import './{component_name}.css';

export const {component_name} = ({{
  children,
  variant = 'primary',
  size = 'medium',
  disabled = false,
  onClick,
  ...props
}}) => {{
  const baseClass = '{component_name.toLowerCase()}';
  const variantClass = `${{baseClass}}--${{variant}}`;
  const sizeClass = `${{baseClass}}--${{size}}`;
  const disabledClass = disabled ? `${{baseClass}}--disabled` : '';
  
  return (
    <button
      className={`${{baseClass}} ${{variantClass}} ${{sizeClass}} ${{disabledClass}}`}
      disabled={{disabled}}
      onClick={{onClick}}
      {{...props}}
    >
      {{children}}
    </button>
  );
}};
""",
            "css_styles": f"""
.{component_name.toLowerCase()} {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 6px;
  font-family: inherit;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}}

.{component_name.toLowerCase()}--primary {{
  background-color: #3b82f6;
  color: white;
}}

.{component_name.toLowerCase()}--primary:hover {{
  background-color: #2563eb;
}}

.{component_name.toLowerCase()}--disabled {{
  opacity: 0.5;
  cursor: not-allowed;
}}
""",
            "usage_example": f"""
import {{{component_name}}} from './components/{component_name}';

function App() {{
  return (
    <{component_name} variant="primary" onClick={() => console.log('Clicked')}}>
      Click Me
    </{component_name}>
  );
}}
"""
        }
        
        return self._format_response({"components": components})