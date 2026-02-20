"""
Backend Developer Agent.

This agent is responsible for backend development including API design,
database schema design, business logic implementation, and authentication.
"""

import logging
from typing import Dict, Any
from .base_agent import BaseAgent, AgentConfig, AgentResponse

logger = logging.getLogger(__name__)


class BackendAgent(BaseAgent):
    """Backend Developer agent for server-side implementation."""
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.capabilities = {
            "api_design": ["REST", "GraphQL"],
            "database_design": ["PostgreSQL", "MongoDB", "SQLite"],
            "authentication": ["JWT", "OAuth2", "Session-based"],
            "business_logic": True,
            "error_handling": True,
            "logging": True,
            "caching": ["Redis", "Memcached"],
            "queue_processing": ["Celery", "RQ"],
            "testing": ["pytest", "unittest"]
        }
        
    async def execute(self, task: Dict[str, Any]) -> AgentResponse:
        """Execute a backend development task."""
        task_type = task.get("type", "")
        
        if task_type == "design_api":
            return await self._design_api(task)
        elif task_type == "design_database":
            return await self._design_database(task)
        elif task_type == "implement_endpoint":
            return await self._implement_endpoint(task)
        elif task_type == "setup_project":
            return await self._setup_project(task)
        else:
            return self._format_response(
                {"error": f"Unknown task type: {task_type}"},
                success=False,
                error=f"Unsupported task type: {task_type}"
            )
            
    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate that this is a backend-related task."""
        task_type = task.get("type", "").lower()
        backend_keywords = ["backend", "api", "database", "server", "endpoint", "auth", "crud"]
        
        return any(keyword in task_type for keyword in backend_keywords)
        
    async def _design_api(self, task: Dict[str, Any]) -> AgentResponse:
        """Design a REST or GraphQL API."""
        requirements = task.get("requirements", {})
        api_type = requirements.get("type", "REST")
        
        # Mock API design
        api_design = {
            "type": api_type,
            "base_path": "/api/v1",
            "authentication": {
                "method": "JWT",
                "endpoints": [
                    {"method": "POST", "path": "/auth/login", "description": "User login"},
                    {"method": "POST", "path": "/auth/register", "description": "User registration"},
                    {"method": "POST", "path": "/auth/refresh", "description": "Refresh token"}
                ]
            },
            "resources": [
                {
                    "name": "users",
                    "endpoints": [
                        {"method": "GET", "path": "/users", "description": "List users", "auth_required": True},
                        {"method": "GET", "path": "/users/{id}", "description": "Get user by ID", "auth_required": True},
                        {"method": "POST", "path": "/users", "description": "Create user", "auth_required": False},
                        {"method": "PUT", "path": "/users/{id}", "description": "Update user", "auth_required": True},
                        {"method": "DELETE", "path": "/users/{id}", "description": "Delete user", "auth_required": True}
                    ]
                },
                {
                    "name": "todos",
                    "endpoints": [
                        {"method": "GET", "path": "/todos", "description": "List todos", "auth_required": True},
                        {"method": "POST", "path": "/todos", "description": "Create todo", "auth_required": True},
                        {"method": "PUT", "path": "/todos/{id}", "description": "Update todo", "auth_required": True},
                        {"method": "DELETE", "path": "/todos/{id}", "description": "Delete todo", "auth_required": True}
                    ]
                }
            ],
            "response_format": {
                "success": {"status": "success", "data": {}},
                "error": {"status": "error", "message": "Error description", "code": "ERROR_CODE"}
            },
            "versioning": "URL path versioning (/api/v1/)",
            "rate_limiting": "100 requests per minute per IP",
            "documentation": "OpenAPI/Swagger specification"
        }
        
        return self._format_response({"api_design": api_design})
        
    async def _design_database(self, task: Dict[str, Any]) -> AgentResponse:
        """Design a database schema."""
        requirements = task.get("requirements", {})
        db_type = requirements.get("database", "PostgreSQL")
        
        # Mock database design
        database_design = {
            "type": db_type,
            "tables": [
                {
                    "name": "users",
                    "columns": [
                        {"name": "id", "type": "UUID", "primary_key": True, "default": "gen_random_uuid()"},
                        {"name": "email", "type": "VARCHAR(255)", "unique": True, "not_null": True},
                        {"name": "password_hash", "type": "VARCHAR(255)", "not_null": True},
                        {"name": "name", "type": "VARCHAR(100)"},
                        {"name": "created_at", "type": "TIMESTAMP", "default": "CURRENT_TIMESTAMP"},
                        {"name": "updated_at", "type": "TIMESTAMP", "default": "CURRENT_TIMESTAMP"}
                    ],
                    "indexes": [
                        {"columns": ["email"], "unique": True},
                        {"columns": ["created_at"]}
                    ]
                },
                {
                    "name": "todos",
                    "columns": [
                        {"name": "id", "type": "UUID", "primary_key": True, "default": "gen_random_uuid()"},
                        {"name": "user_id", "type": "UUID", "foreign_key": "users.id"},
                        {"name": "title", "type": "VARCHAR(255)", "not_null": True},
                        {"name": "description", "type": "TEXT"},
                        {"name": "completed", "type": "BOOLEAN", "default": "false"},
                        {"name": "due_date", "type": "DATE"},
                        {"name": "created_at", "type": "TIMESTAMP", "default": "CURRENT_TIMESTAMP"},
                        {"name": "updated_at", "type": "TIMESTAMP", "default": "CURRENT_TIMESTAMP"}
                    ],
                    "indexes": [
                        {"columns": ["user_id"]},
                        {"columns": ["completed"]},
                        {"columns": ["due_date"]}
                    ],
                    "foreign_keys": [
                        {"column": "user_id", "references": "users.id", "on_delete": "CASCADE"}
                    ]
                }
            ],
            "migrations": [
                "001_initial_schema.sql",
                "002_add_user_profile.sql",
                "003_add_todo_categories.sql"
            ],
            "seed_data": {
                "users": [
                    {"email": "admin@example.com", "name": "Admin User"},
                    {"email": "user@example.com", "name": "Regular User"}
                ]
            }
        }
        
        return self._format_response({"database_design": database_design})
        
    async def _implement_endpoint(self, task: Dict[str, Any]) -> AgentResponse:
        """Implement a specific API endpoint."""
        endpoint_spec = task.get("endpoint", {})
        method = endpoint_spec.get("method", "GET")
        path = endpoint_spec.get("path", "/api/example")
        
        # Mock endpoint implementation
        if method == "GET" and "users" in path:
            implementation = {
                "language": "Python (FastAPI)",
                "code": f"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User
from ..schemas import UserSchema

router = APIRouter()

@router.get("{path}", response_model=List[UserSchema])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    \"\"\"
    Retrieve a list of users.
    
    Parameters:
    - skip: Number of records to skip (for pagination)
    - limit: Maximum number of records to return
    
    Returns:
    List of user objects
    \"\"\"
    users = db.query(User).offset(skip).limit(limit).all()
    return users
""",
                "dependencies": ["fastapi", "sqlalchemy", "pydantic"],
                "tests": f"""
import pytest
from fastapi.testclient import TestClient
from ..main import app

client = TestClient(app)

def test_get_users():
    response = client.get("{path}")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    
def test_get_users_pagination():
    response = client.get("{path}?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 10
"""
            }
        elif method == "POST" and "auth/login" in path:
            implementation = {
                "language": "Python (FastAPI)",
                "code": f"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from ..database import get_db
from ..models import User
from ..auth import authenticate_user, create_access_token
from ..config import settings

router = APIRouter()

@router.post("{path}")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    \"\"\"
    Authenticate user and return access token.
    
    Parameters:
    - username: User's email address
    - password: User's password
    
    Returns:
    Access token and token type
    \"\"\"
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={{'WWW-Authenticate': 'Bearer'}},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={{"sub": user.email}}, expires_delta=access_token_expires
    )
    
    return {{
        "access_token": access_token,
        "token_type": "bearer"
    }}
""",
                "dependencies": ["fastapi", "sqlalchemy", "python-jose", "passlib"],
                "tests": f"""
import pytest
from fastapi.testclient import TestClient
from ..main import app

client = TestClient(app)

def test_login_success():
    response = client.post(
        "{path}",
        data={{"username": "test@example.com", "password": "password123"}}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    
def test_login_failure():
    response = client.post(
        "{path}",
        data={{"username": "wrong@example.com", "password": "wrong"}}
    )
    assert response.status_code == 401
"""
            }
        else:
            implementation = {
                "language": "Python (FastAPI)",
                "code": f"""
from fastapi import APIRouter

router = APIRouter()

@router.{method.lower()}("{path}")
async def {method.lower()}_{path.replace('/', '_').replace('{', '').replace('}', '')}():
    \"\"\"
    {method} {path} endpoint implementation.
    \"\"\"
    return {{"message": "{method} {path} endpoint implemented"}}
""",
                "dependencies": ["fastapi"],
                "tests": f"""
import pytest
from fastapi.testclient import TestClient
from ..main import app

client = TestClient(app)

def test_{method.lower()}_{path.replace('/', '_').replace('{', '').replace('}', '')}():
    response = client.{method.lower()}("{path}")
    assert response.status_code == 200
"""
            }
        
        return self._format_response({"implementation": implementation})
        
    async def _setup_project(self, task: Dict[str, Any]) -> AgentResponse:
        """Set up a new backend project."""
        project_config = task.get("config", {})
        
        # Mock project setup
        project = {
            "framework": project_config.get("framework", "FastAPI"),
            "database": project_config.get("database", "PostgreSQL"),
            "authentication": project_config.get("authentication", "JWT"),
            "files": {
                "requirements.txt": """
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.12.1
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pydantic-settings==2.1.0
""",
                "docker-compose.yml": """
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/app
    depends_on:
      - db
    volumes:
      - ./app:/app

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=app
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
""",
                "alembic.ini": """
[alembic]
script_location = alembic
sqlalchemy.url = postgresql://user:password@localhost:5432/app

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic
"""
            },
            "directory_structure": [
                "app/",
                "  __init__.py",
                "  main.py",
                "  database.py",
                "  models.py",
                "  schemas.py",
                "  crud.py",
                "  auth.py",
                "  api/",
                "    __init__.py",
                "    endpoints/",
                "      __init__.py",
                "      users.py",
                "      items.py",
                "  core/",
                "    __init__.py",
                "    config.py",
                "    security.py",
                "alembic/",
                "  versions/",
                "  env.py",
                "  script.py.mako"
            ]
        }
        
        return self._format_response({"project": project})