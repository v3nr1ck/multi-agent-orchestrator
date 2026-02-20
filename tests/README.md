# Testing

This directory contains tests for the multi-agent orchestrator.

## Test Structure

```
tests/
├── unit/              # Unit tests
│   ├── core/         # Tests for core modules
│   ├── agents/       # Tests for agent implementations
│   ├── integrations/ # Tests for integrations
│   └── models/       # Tests for data models
├── integration/       # Integration tests
│   ├── api/          # API integration tests
│   ├── agents/       # Agent integration tests
│   └── workflows/    # End-to-end workflow tests
├── e2e/              # End-to-end tests
│   ├── scenarios/    # Test scenarios
│   └── fixtures/     # Test fixtures
└── conftest.py       # Pytest configuration
```

## Test Types

### Unit Tests
- Test individual components in isolation
- Mock external dependencies
- Fast execution
- High coverage target: 80%

### Integration Tests
- Test interactions between components
- Use real dependencies where possible
- Test API endpoints and workflows
- Medium execution speed

### End-to-End Tests
- Test complete user workflows
- Use real services (or close approximations)
- Simulate real user scenarios
- Slower execution, run less frequently

## Running Tests

### Prerequisites
```bash
pip install pytest pytest-asyncio pytest-cov
```

### Run All Tests
```bash
pytest tests/
```

### Run Unit Tests Only
```bash
pytest tests/unit/
```

### Run with Coverage
```bash
pytest tests/ --cov=orchestrator --cov-report=html
```

### Run Specific Test File
```bash
pytest tests/unit/core/test_coordinator.py
```

## Test Configuration

See `conftest.py` for:
- Pytest fixtures
- Test configuration
- Mock setups
- Test data

## Writing Tests

### Example Unit Test
```python
import pytest
from orchestrator.core.coordinator import Coordinator

@pytest.mark.asyncio
async def test_coordinator_initialization():
    """Test that coordinator initializes correctly."""
    coordinator = Coordinator()
    assert coordinator.active_tasks == {}
    assert coordinator.agent_registry == {}
```

### Example Integration Test
```python
import pytest
from orchestrator.integrations.slack_webhook import SlackWebhookHandler

@pytest.mark.asyncio
async def test_slack_signature_verification():
    """Test Slack signature verification."""
    handler = SlackWebhookHandler("test_secret")
    # Test signature verification logic
```

## Test Data

- Use fixtures for reusable test data
- Store test data in `fixtures/` directory
- Use factories for complex object creation
- Clean up test data after tests

## Continuous Integration

Tests are automatically run on:
- Push to main branch
- Pull requests
- Scheduled nightly runs

## Coverage Requirements

- Overall coverage: ≥ 80%
- Critical modules: ≥ 90%
- New code: ≥ 85%

## Mocking

Use appropriate mocking strategies:
- `unittest.mock` for Python standard library
- `pytest-mock` for pytest integration
- Custom mocks for complex dependencies

## Performance Testing

Performance tests are located in `tests/performance/`:
- Load testing
- Stress testing
- Benchmarking