"""
Pytest configuration and fixtures for the multi-agent orchestrator tests.
"""

import asyncio
import pytest
import pytest_asyncio
from typing import Dict, Any, AsyncGenerator
from unittest.mock import AsyncMock, MagicMock, patch

# Configure pytest
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "slow: mark test as slow (skip with -m 'not slow')"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as end-to-end test"
    )


# Async fixtures
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def mock_agent_response() -> Dict[str, Any]:
    """Fixture for mock agent response."""
    return {
        "success": True,
        "content": {
            "result": "Mock result",
            "artifacts": [{"type": "code", "content": "print('test')"}]
        },
        "error": None,
        "execution_time": 0.1,
        "metadata": {"agent": "mock_agent"}
    }


@pytest_asyncio.fixture
async def mock_task() -> Dict[str, Any]:
    """Fixture for mock task."""
    return {
        "id": "task_001",
        "title": "Test Task",
        "description": "Test task description",
        "type": "development",
        "status": "pending",
        "priority": "medium",
        "assigned_agent": None,
        "estimated_hours": 2.0,
        "dependencies": [],
        "artifacts": [],
        "metadata": {}
    }


@pytest_asyncio.fixture
async def mock_project_plan() -> Dict[str, Any]:
    """Fixture for mock project plan."""
    return {
        "id": "plan_001",
        "request_id": "req_001",
        "project_name": "Test Project",
        "description": "Test project description",
        "epics": [
            {
                "id": "EPIC-001",
                "name": "Test Epic",
                "description": "Test epic description",
                "priority": "high"
            }
        ],
        "stories": [
            {
                "id": "STORY-001",
                "title": "Test Story",
                "description": "Test story description",
                "estimated_points": 3,
                "assigned_agent": "backend",
                "dependencies": []
            }
        ],
        "status": "draft"
    }


@pytest_asyncio.fixture
async def mock_coordinator():
    """Fixture for mock coordinator."""
    from orchestrator.core.coordinator import Coordinator
    
    coordinator = Coordinator()
    
    # Mock the message queue to avoid background task issues
    coordinator.message_queue = AsyncMock()
    coordinator.message_queue.get = AsyncMock(return_value=None)
    
    return coordinator


@pytest_asyncio.fixture
async def mock_dispatcher():
    """Fixture for mock dispatcher."""
    from orchestrator.core.dispatcher import Dispatcher
    
    dispatcher = Dispatcher()
    return dispatcher


@pytest_asyncio.fixture
async def mock_state_manager():
    """Fixture for mock state manager."""
    from orchestrator.core.state_manager import StateManager
    
    # Use in-memory database for tests
    state_manager = StateManager(storage_path=None)
    yield state_manager
    state_manager.close()


@pytest_asyncio.fixture
async def mock_slack_handler():
    """Fixture for mock Slack webhook handler."""
    from orchestrator.integrations.slack_webhook import SlackWebhookHandler
    
    handler = SlackWebhookHandler("test_signing_secret", "test_bot_token")
    
    # Mock the session to avoid actual HTTP calls
    handler.session = AsyncMock()
    handler.session.post = AsyncMock()
    
    return handler


@pytest_asyncio.fixture
async def mock_kanban_integration():
    """Fixture for mock Kanban integration."""
    from orchestrator.integrations.kanban import MockKanbanIntegration
    
    integration = MockKanbanIntegration()
    await integration.authenticate()
    return integration


@pytest_asyncio.fixture
async def mock_code_puppy_wrapper():
    """Fixture for mock code_puppy wrapper."""
    from orchestrator.integrations.code_puppy_wrapper import CodePuppyWrapper
    
    wrapper = CodePuppyWrapper()
    
    # Mock the execute_agent_command method
    wrapper.execute_agent_command = AsyncMock(return_value={
        "output": "Mock code_puppy output",
        "success": True
    })
    
    return wrapper


@pytest_asyncio.fixture
async def mock_base_agent():
    """Fixture for mock base agent."""
    from orchestrator.agents.base_agent import AgentConfig, MockAgent
    
    config = AgentConfig(
        agent_type="test_agent",
        model="test_model",
        temperature=0.7
    )
    
    agent = MockAgent(config)
    return agent


# Test data fixtures
@pytest.fixture
def sample_user_request() -> Dict[str, Any]:
    """Fixture for sample user request."""
    return {
        "id": "req_001",
        "content": "Build a todo app with user authentication",
        "source": "slack",
        "user_id": "user_001",
        "channel": "C123456",
        "priority": "medium",
        "metadata": {}
    }


@pytest.fixture
def sample_agent_request() -> Dict[str, Any]:
    """Fixture for sample agent request."""
    return {
        "message_id": "msg_001",
        "sender": "pm_agent",
        "recipient": "ux_agent",
        "message_type": "request",
        "content": {
            "action": "create_wireframes",
            "parameters": {"feature": "user_dashboard"}
        },
        "priority": "medium",
        "requires_response": True
    }


# Mock patches
@pytest.fixture
def mock_openai():
    """Fixture to mock OpenAI API calls."""
    with patch('openai.ChatCompletion.create') as mock:
        mock.return_value = {
            "choices": [{
                "message": {
                    "content": "Mock OpenAI response",
                    "role": "assistant"
                }
            }],
            "usage": {
                "total_tokens": 100,
                "prompt_tokens": 50,
                "completion_tokens": 50
            }
        }
        yield mock


@pytest.fixture
def mock_anthropic():
    """Fixture to mock Anthropic API calls."""
    with patch('anthropic.Anthropic') as mock:
        instance = mock.return_value
        instance.messages.create.return_value = MagicMock(
            content=[MagicMock(text="Mock Anthropic response")],
            usage=MagicMock(
                input_tokens=50,
                output_tokens=50
            )
        )
        yield mock


# Environment fixtures
@pytest.fixture(autouse=True)
def test_environment(monkeypatch):
    """Set up test environment."""
    # Set test environment variables
    monkeypatch.setenv("TEST_ENV", "true")
    monkeypatch.setenv("OPENAI_API_KEY", "test_key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test_key")
    monkeypatch.setenv("GOOGLE_API_KEY", "test_key")
    
    # Ensure we're in test mode
    monkeypatch.setattr("orchestrator.config.settings.environment", "test")