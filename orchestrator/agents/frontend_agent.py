"""
Frontend Developer Agent.

This agent is responsible for frontend development including React components,
CSS styling, state management, and API integration.
"""

import logging
from typing import Dict, Any
from .base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class FrontendAgent(BaseAgent):
    """Frontend Developer agent for UI implementation."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.capabilities = {
            "react_development": True,
            "vue_development": False,
            "angular_development": False,
            "typescript": True,
            "css_frameworks": ["Tailwind CSS", "styled-components"],
            "state_management": ["Redux", "Context API", "Zustand"],
            "api_integration": True,
            "testing": ["Jest", "React Testing Library"],
            "performance_optimization": True
        }
        
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """Execute a frontend development task."""
        task_type = task.get("type", "")
        
        if task_type == "create_component":
            return await self._create_component(task)
        elif task_type == "implement_feature":
            return await self._implement_feature(task)
        elif task_type == "setup_project":
            return await self._setup_project(task)
        elif task_type == "write_tests":
            return await self._write_tests(task)
        else:
            return self._format_response(
                {"error": f"Unknown task type: {task_type}"},
                success=False,
                error=f"Unsupported task type: {task_type}"
            )
            
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate that this is a frontend-related task."""
        task_type = task.get("type", "").lower()
        frontend_keywords = ["frontend", "react", "component", "ui", "css", "javascript", "typescript"]
        
        return any(keyword in task_type for keyword in frontend_keywords)
        
    async def _create_component(self, task: Dict[str, Any]) -> AgentResponse:
        """Create a React component based on specifications."""
        component_spec = task.get("component", {})
        component_name = component_spec.get("name", "ExampleComponent")
        props = component_spec.get("props", [])
        
        # Generate component code
        props_interface = ""
        props_destructuring = ""
        default_props = ""
        
        if props:
            props_interface = "interface " + component_name + "Props {\n"
            for prop in props:
                prop_name = prop.get("name", "prop")
                prop_type = prop.get("type", "any")
                prop_default = prop.get("default")
                props_interface += f"  {prop_name}: {prop_type};\n"
                
                props_destructuring += prop_name
                if prop_default is not None:
                    props_destructuring += f" = {prop_default}"
                props_destructuring += ", "
                
                if prop_default is not None:
                    default_props += f"{component_name}.defaultProps = {{\n"
                    default_props += f"  {prop_name}: {prop_default},\n"
                    default_props += "};\n"
            props_interface += "}\n"
            props_destructuring = props_destructuring.rstrip(", ")
        
        component_code = f"""
import React from 'react';
import './{component_name}.css';

{props_interface if props else ''}

export const {component_name} = ({{
  {props_destructuring if props else ''}
  children,
  ...rest
}}{': ' + component_name + 'Props' if props else ''}) => {{
  return (
    <div className="{component_name.toLowerCase()}" {{...rest}}>
      {{children}}
    </div>
  );
}};

{default_props if default_props else ''}
"""
        
        # Generate CSS
        css_code = f"""
.{component_name.lower()} {{
  /* Component styles */
  display: block;
  box-sizing: border-box;
}}
"""
        
        # Generate test file
        test_code = f"""
import React from 'react';
import {{ render, screen }} from '@testing-library/react';
import {{{component_name}}} from './{component_name}';

describe('{component_name}', () => {{
  it('renders without crashing', () => {{
    render(<{component_name}>Test Content</{component_name}>);
    expect(screen.getByText('Test Content')).toBeInTheDocument();
  }});
  
  it('applies custom className', () => {{
    render(<{component_name} className="custom-class">Test</{component_name}>);
    expect(screen.getByText('Test')).toHaveClass('custom-class');
  }});
}});
"""
        
        return self._format_response({
            "component": {
                "name": component_name,
                "files": {
                    f"{component_name}.tsx": component_code,
                    f"{component_name}.css": css_code,
                    f"{component_name}.test.tsx": test_code
                },
                "exports": [component_name],
                "dependencies": ["react", "@testing-library/react"]
            }
        })
        
    async def _implement_feature(self, task: Dict[str, Any]) -> AgentResponse:
        """Implement a complete frontend feature."""
        feature_spec = task.get("feature", {})
        feature_name = feature_spec.get("name", "UserProfile")
        
        # Mock feature implementation
        feature = {
            "name": feature_name,
            "components": [
                {
                    "name": f"{feature_name}Container",
                    "type": "container",
                    "description": "Main container component with business logic"
                },
                {
                    "name": f"{feature_name}Form",
                    "type": "form",
                    "description": "Form for editing profile information"
                },
                {
                    "name": f"{feature_name}Display",
                    "type": "display",
                    "description": "Component to display profile information"
                }
            ],
            "hooks": [
                {
                    "name": f"use{feature_name}",
                    "description": "Custom hook for {feature_name} logic"
                }
            ],
            "routes": [
                {
                    "path": f"/{feature_name.lower()}",
                    "component": f"{feature_name}Page",
                    "exact": True
                }
            ],
            "api_integration": {
                "endpoints": [
                    f"GET /api/{feature_name.lower()}",
                    f"PUT /api/{feature_name.lower()}"
                ],
                "types": f"{feature_name}ApiTypes.ts"
            }
        }
        
        return self._format_response({"feature": feature})
        
    async def _setup_project(self, task: Dict[str, Any]) -> AgentResponse:
        """Set up a new frontend project."""
        project_config = task.get("config", {})
        
        # Mock project setup
        project = {
            "framework": project_config.get("framework", "React"),
            "typescript": project_config.get("typescript", True),
            "styling": project_config.get("styling", "Tailwind CSS"),
            "state_management": project_config.get("state_management", "Context API"),
            "testing": project_config.get("testing", ["Jest", "React Testing Library"]),
            "files": {
                "package.json": {
                    "dependencies": {
                        "react": "^18.0.0",
                        "react-dom": "^18.0.0",
                        "react-router-dom": "^6.0.0"
                    },
                    "devDependencies": {
                        "typescript": "^5.0.0",
                        "tailwindcss": "^3.0.0",
                        "jest": "^29.0.0"
                    }
                },
                "tsconfig.json": {
                    "compilerOptions": {
                        "target": "ES2020",
                        "lib": ["DOM", "DOM.Iterable", "ES2020"],
                        "jsx": "react-jsx",
                        "strict": True
                    }
                },
                "tailwind.config.js": {
                    "content": ["./src/**/*.{js,jsx,ts,tsx}"],
                    "theme": {
                        "extend": {}
                    }
                }
            },
            "directory_structure": [
                "src/",
                "  components/",
                "  hooks/",
                "  pages/",
                "  styles/",
                "  utils/",
                "  App.tsx",
                "  index.tsx"
            ]
        }
        
        return self._format_response({"project": project})
        
    async def _write_tests(self, task: Dict[str, Any]) -> AgentResponse:
        """Write tests for frontend components."""
        components = task.get("components", [])
        
        # Mock test generation
        tests = []
        for component in components:
            component_name = component.get("name", "Component")
            test_suite = {
                "component": component_name,
                "test_file": f"{component_name}.test.tsx",
                "tests": [
                    {
                        "name": "renders without crashing",
                        "code": f"""
test('renders without crashing', () => {{
  render(<{component_name} />);
  expect(screen.getByRole('presentation')).toBeInTheDocument();
}});
"""
                    },
                    {
                        "name": "handles props correctly",
                        "code": f"""
test('handles props correctly', () => {{
  render(<{component_name} testProp="value" />);
  expect(screen.getByTestId('{component_name.lower()}')).toHaveAttribute('data-prop', 'value');
}});
"""
                    }
                ]
            }
            tests.append(test_suite)
        
        return self._format_response({"tests": tests})