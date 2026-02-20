"""
QA (Quality Assurance) Agent.

This agent is responsible for testing, quality assurance, bug reporting,
and validation of deliverables from other agents.
"""

import logging
from typing import Dict, Any, List
from .base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class QAAgent(BaseAgent):
    """Quality Assurance agent for testing and validation."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.capabilities = {
            "test_planning": True,
            "test_case_generation": True,
            "automated_testing": ["unit", "integration", "e2e"],
            "manual_testing": True,
            "bug_reporting": True,
            "performance_testing": True,
            "security_testing": True,
            "accessibility_testing": True,
            "test_documentation": True
        }
        
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """Execute a QA-related task."""
        task_type = task.get("type", "")
        
        if task_type == "create_test_plan":
            return await self._create_test_plan(task)
        elif task_type == "generate_test_cases":
            return await self._generate_test_cases(task)
        elif task_type == "review_code":
            return await self._review_code(task)
        elif task_type == "run_tests":
            return await self._run_tests(task)
        elif task_type == "report_bugs":
            return await self._report_bugs(task)
        else:
            return self._format_response(
                {"error": f"Unknown task type: {task_type}"},
                success=False,
                error=f"Unsupported task type: {task_type}"
            )
            
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate that this is a QA-related task."""
        task_type = task.get("type", "").lower()
        qa_keywords = ["test", "qa", "quality", "review", "bug", "validation", "verify"]
        
        return any(keyword in task_type for keyword in qa_keywords)
        
    async def _create_test_plan(self, task: Dict[str, Any]) -> AgentResponse:
        """Create a comprehensive test plan."""
        project_info = task.get("project", {})
        
        # Mock test plan
        test_plan = {
            "project": project_info.get("name", "Unknown Project"),
            "scope": {
                "in_scope": [
                    "All user-facing features",
                    "API endpoints",
                    "Database operations",
                    "Authentication flows",
                    "Error handling"
                ],
                "out_of_scope": [
                    "Third-party integrations",
                    "Load testing beyond 1000 users",
                    "Browser compatibility beyond Chrome, Firefox, Safari"
                ]
            },
            "testing_types": [
                {
                    "type": "Unit Testing",
                    "tools": ["pytest", "Jest"],
                    "coverage_target": "80%",
                    "responsible": "Development team"
                },
                {
                    "type": "Integration Testing",
                    "tools": ["pytest", "Postman"],
                    "coverage_target": "70%",
                    "responsible": "QA team"
                },
                {
                    "type": "End-to-End Testing",
                    "tools": ["Playwright", "Cypress"],
                    "coverage_target": "60%",
                    "responsible": "QA team"
                },
                {
                    "type": "Performance Testing",
                    "tools": ["k6", "Locust"],
                    "targets": ["< 2s page load", "< 100ms API response"],
                    "responsible": "QA team"
                },
                {
                    "type": "Security Testing",
                    "tools": ["Bandit", "OWASP ZAP"],
                    "focus": ["SQL injection", "XSS", "Authentication bypass"],
                    "responsible": "Security team"
                }
            ],
            "test_environment": {
                "development": "http://localhost:8000",
                "staging": "https://staging.example.com",
                "production": "https://example.com"
            },
            "schedule": {
                "unit_tests": "Continuous (on each commit)",
                "integration_tests": "Nightly",
                "e2e_tests": "Before each release",
                "performance_tests": "Weekly",
                "security_tests": "Monthly"
            },
            "exit_criteria": [
                "All critical bugs resolved",
                "Test coverage targets met",
                "Performance targets achieved",
                "Security scan clean"
            ]
        }
        
        return self._format_response({"test_plan": test_plan})
        
    async def _generate_test_cases(self, task: Dict[str, Any]) -> AgentResponse:
        """Generate test cases for a feature or component."""
        feature_spec = task.get("feature", {})
        feature_name = feature_spec.get("name", "Unknown Feature")
        
        # Mock test cases
        test_cases = {
            "feature": feature_name,
            "test_cases": [
                {
                    "id": "TC-001",
                    "name": f"{feature_name} - Happy Path",
                    "description": "Test the feature with valid inputs",
                    "preconditions": ["User is logged in", "Feature is accessible"],
                    "steps": [
                        "Navigate to feature page",
                        "Enter valid data",
                        "Submit form",
                        "Verify success message"
                    ],
                    "expected_result": "Feature works correctly, success message displayed",
                    "priority": "High",
                    "type": "Functional"
                },
                {
                    "id": "TC-002",
                    "name": f"{feature_name} - Invalid Input",
                    "description": "Test the feature with invalid inputs",
                    "preconditions": ["User is logged in", "Feature is accessible"],
                    "steps": [
                        "Navigate to feature page",
                        "Enter invalid data (e.g., empty required field)",
                        "Submit form"
                    ],
                    "expected_result": "Appropriate error message displayed, form not submitted",
                    "priority": "High",
                    "type": "Error Handling"
                },
                {
                    "id": "TC-003",
                    "name": f"{feature_name} - Edge Cases",
                    "description": "Test edge cases and boundary values",
                    "preconditions": ["User is logged in", "Feature is accessible"],
                    "steps": [
                        "Navigate to feature page",
                        "Enter maximum allowed values",
                        "Submit form",
                        "Verify handling of edge cases"
                    ],
                    "expected_result": "Feature handles edge cases gracefully",
                    "priority": "Medium",
                    "type": "Boundary"
                },
                {
                    "id": "TC-004",
                    "name": f"{feature_name} - Performance",
                    "description": "Test performance under normal load",
                    "preconditions": ["Feature is accessible"],
                    "steps": [
                        "Measure page load time",
                        "Measure API response time",
                        "Test with multiple concurrent users"
                    ],
                    "expected_result": "Performance within acceptable limits (< 2s load time)",
                    "priority": "Medium",
                    "type": "Performance"
                },
                {
                    "id": "TC-005",
                    "name": f"{feature_name} - Security",
                    "description": "Test for common security vulnerabilities",
                    "preconditions": ["Feature is accessible"],
                    "steps": [
                        "Test for SQL injection",
                        "Test for XSS vulnerabilities",
                        "Verify authentication requirements"
                    ],
                    "expected_result": "No security vulnerabilities found",
                    "priority": "Critical",
                    "type": "Security"
                }
            ],
            "automation_candidates": ["TC-001", "TC-002", "TC-003"],
            "manual_tests": ["TC-004", "TC-005"]
        }
        
        return self._format_response({"test_cases": test_cases})
        
    async def _review_code(self, task: Dict[str, Any]) -> AgentResponse:
        """Review code for quality issues."""
        code_content = task.get("code", "")
        
        # Mock code review
        review_results = {
            "code_quality": {
                "issues": [
                    {
                        "type": "Style",
                        "file": "app/models.py",
                        "line": 42,
                        "description": "Line too long (120 characters)",
                        "severity": "Low",
                        "suggestion": "Break line at 79 characters"
                    },
                    {
                        "type": "Logic",
                        "file": "app/utils.py",
                        "line": 15,
                        "description": "Potential null pointer exception",
                        "severity": "Medium",
                        "suggestion": "Add null check before accessing attribute"
                    },
                    {
                        "type": "Security",
                        "file": "app/auth.py",
                        "line": 78,
                        "description": "Hardcoded secret in source code",
                        "severity": "High",
                        "suggestion": "Move to environment variable"
                    }
                ],
                "metrics": {
                    "complexity": "Medium",
                    "maintainability": "Good",
                    "test_coverage": "75%"
                }
            },
            "best_practices": {
                "followed": [
                    "Consistent naming conventions",
                    "Proper error handling",
                    "Modular design"
                ],
                "violations": [
                    "Missing docstrings for public methods",
                    "Inconsistent logging levels"
                ]
            },
            "security_analysis": {
                "vulnerabilities": [
                    "Potential SQL injection in raw query",
                    "Missing input validation on user input"
                ],
                "recommendations": [
                    "Use parameterized queries",
                    "Implement input sanitization"
                ]
            },
            "overall_assessment": {
                "score": 7.5,
                "status": "Needs Improvement",
                "recommendations": [
                    "Address high-severity security issues",
                    "Improve test coverage to 80%",
                    "Add comprehensive documentation"
                ]
            }
        }
        
        return self._format_response({"code_review": review_results})
        
    async def _run_tests(self, task: Dict[str, Any]) -> AgentResponse:
        """Run automated tests and report results."""
        test_suite = task.get("test_suite", "unit")
        
        # Mock test results
        test_results = {
            "suite": test_suite,
            "timestamp": "2024-01-15T10:30:00Z",
            "summary": {
                "total_tests": 42,
                "passed": 38,
                "failed": 3,
                "skipped": 1,
                "duration_seconds": 12.5
            },
            "failures": [
                {
                    "test": "test_user_registration_invalid_email",
                    "file": "tests/test_auth.py",
                    "line": 125,
                    "error": "AssertionError: Expected status code 400, got 200",
                    "stack_trace": "File \"/app/tests/test_auth.py\", line 125, in test_user_registration_invalid_email\n    assert response.status_code == 400\nAssertionError: Expected status code 400, got 200"
                },
                {
                    "test": "test_todo_completion",
                    "file": "tests/test_todos.py",
                    "line": 89,
                    "error": "TimeoutError: API call timed out after 5 seconds",
                    "stack_trace": "File \"/app/tests/test_todos.py\", line 89, in test_todo_completion\n    response = client.put(f\"/todos/{todo_id}/complete\")\nTimeoutError: API call timed out after 5 seconds"
                }
            ],
            "performance_metrics": {
                "average_response_time_ms": 125,
                "p95_response_time_ms": 210,
                "requests_per_second": 45,
                "error_rate": "2.3%"
            },
            "recommendations": [
                "Fix email validation logic in registration endpoint",
                "Increase timeout for todo completion endpoint",
                "Consider adding retry logic for flaky tests"
            ]
        }
        
        return self._format_response({"test_results": test_results})
        
    async def _report_bugs(self, task: Dict[str, Any]) -> AgentResponse:
        """Generate bug reports from test failures or issues."""
        issues = task.get("issues", [])
        
        # Mock bug reports
        bug_reports = []
        for i, issue in enumerate(issues, 1):
            bug_report = {
                "id": f"BUG-{i:03d}",
                "title": issue.get("title", f"Bug #{i}"),
                "description": issue.get("description", "No description provided"),
                "steps_to_reproduce": [
                    "1. Navigate to the affected page",
                    "2. Perform the action that triggers the bug",
                    "3. Observe the incorrect behavior"
                ],
                "expected_behavior": "The feature should work as specified in requirements",
                "actual_behavior": issue.get("actual_behavior", "Bug occurs"),
                "environment": {
                    "browser": "Chrome 120",
                    "os": "Windows 11",
                    "url": "https://example.com/feature"
                },
                "severity": issue.get("severity", "Medium"),
                "priority": issue.get("priority", "Medium"),
                "assigned_to": "Development team",
                "attachments": ["screenshot.png", "console_logs.txt"],
                "reproduction_rate": "100% (5/5 attempts)",
                "notes": "This bug blocks the user registration flow"
            }
            bug_reports.append(bug_report)
        
        if not bug_reports:
            # Create a sample bug report
            bug_reports.append({
                "id": "BUG-001",
                "title": "User registration fails with valid email",
                "description": "The user registration endpoint returns 500 error when a valid email is provided",
                "steps_to_reproduce": [
                    "1. Navigate to /register",
                    "2. Enter a valid email address and password",
                    "3. Click 'Register' button"
                ],
                "expected_behavior": "User should be registered successfully and redirected to dashboard",
                "actual_behavior": "Server returns 500 Internal Server Error",
                "environment": {
                    "browser": "Any",
                    "os": "Any",
                    "url": "http://localhost:8000/register"
                },
                "severity": "Critical",
                "priority": "High",
                "assigned_to": "Backend team",
                "attachments": [],
                "reproduction_rate": "100%",
                "notes": "This blocks all new user registrations"
            })
        
        return self._format_response({"bug_reports": bug_reports})