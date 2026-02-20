# Multi-Agent Orchestrator

A sophisticated orchestrator that coordinates specialized AI agents (built with code_puppy) through Slack webhook and a lightweight desktop application.

## Overview

The Multi-Agent Orchestrator is a system that manages a team of specialized AI agents to handle software development projects from initial request to completion. It coordinates Project Manager, UX Designer, Frontend Developer, Backend Developer, and QA Engineer agents to deliver complete software solutions.

## Features

- **Multi-Agent Coordination**: Manages 5 specialized agents (PM, UX, Frontend, Backend, QA)
- **Dual Interface**: Slack webhook integration + cross-platform desktop application
- **Intelligent Workflow**: User request → Planning → Validation → Development → QA → Completion
- **Cost Optimization**: Smart model selection based on task requirements and cost constraints
- **Real-time Monitoring**: Dashboard for tracking agent status and task progress
- **Extensible Architecture**: Plugin system for new agents and integrations

## Architecture

```mermaid
graph TB
    User[User Input] --> Slack[Slack Webhook]
    User --> Desktop[Desktop App]
    
    Slack --> Orchestrator[Orchestrator Core]
    Desktop --> Orchestrator
    
    Orchestrator --> PM[Assistant PM Agent]
    
    PM --> Planner[Planning Module]
    PM --> SpecWriter[Specification Writer]
    PM --> Validator[User Validation]
    
    Validator -->|Approved| StoryCreator[Story Creator]
    StoryCreator --> Kanban[Kanban Board Manager]
    
    Kanban --> TaskDispatcher[Task Dispatcher]
    
    TaskDispatcher --> UX[UX Designer Agent]
    TaskDispatcher --> FE[Frontend Dev Agent]
    TaskDispatcher --> BE[Backend Dev Agent]
    
    UX --> Workflow[Development Workflow]
    FE --> Workflow
    BE --> Workflow
    
    Workflow --> QA[QA Dev Agent]
    QA --> Completion[Task Completion]
    
    Completion --> Updates[Status Updates]
    Updates --> Slack
    Updates --> Desktop
```

## Directory Structure

```
multi_agent_orchestrator/
├── orchestrator/           # Core orchestration logic
│   ├── core/              # Coordinator, dispatcher, state manager
│   ├── agents/            # Specialized agent implementations
│   ├── integrations/      # Slack, Kanban, code_puppy integrations
│   └── models/            # Data models (Pydantic)
├── desktop_app/           # Desktop application (Electron/Tauri)
├── config/                # Configuration files (YAML)
├── tests/                 # Test suite
├── docs/                  # Documentation
├── scripts/               # Utility scripts
└── data/                  # Persistent data (database, logs)
```

## Installation

### Prerequisites

Before installing, ensure you have the following:

- **Python 3.9+** (with pip)
- **Node.js 18+** (for desktop app development)
- **Git** (for version control)
- **API keys** for LLM providers (OpenAI, Anthropic, Google, etc.)
- **Virtual environment** support (venv or conda recommended)

### Step-by-Step Installation

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd multi_agent_orchestrator
```

#### 2. Set Up Python Environment

Create and activate a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

#### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

For development with additional tools:

```bash
pip install -r requirements-dev.txt
```

#### 4. Install Node.js Dependencies (for Desktop App)

```bash
cd desktop_app
npm install
cd ..
```

#### 5. Configure Environment Variables

Copy the example environment file and update with your API keys:

```bash
cp .env.example .env
```

Edit the `.env` file with your preferred text editor:

```bash
# .env example configuration
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
DATABASE_URL=sqlite:///data/orchestrator.db
LOG_LEVEL=INFO
```

#### 6. Initialize Configuration Files

Copy the example configuration files:

```bash
cp config/agents.yaml.example config/agents.yaml
cp config/models.yaml.example config/models.yaml
cp config/settings.yaml.example config/settings.yaml
```

Review and customize the configuration files as needed:

- `config/agents.yaml`: Configure agent models, capabilities, and system prompts
- `config/models.yaml`: Configure LLM providers and model selection rules
- `config/settings.yaml`: Configure server, database, and integration settings

#### 7. Set Up Database

Initialize the SQLite database:

```bash
python scripts/init_db.py
```

Or run the setup script which includes database initialization:

```bash
./scripts/setup.sh
```

#### 8. Verify Installation

Run the test suite to verify everything is working:

```bash
pytest tests/ -v
```

### Alternative Installation Methods

#### Using Docker

Build and run with Docker:

```bash
docker build -t multi-agent-orchestrator .
docker run -p 8000:8000 -v $(pwd)/data:/app/data multi-agent-orchestrator
```

#### Using Docker Compose

For a complete setup with database and monitoring:

```bash
docker-compose up -d
```

### Quick Start

Once installed, start the orchestrator:

```bash
# Start the FastAPI server
python -m uvicorn orchestrator.main:app --reload --host 0.0.0.0 --port 8000
```

Access the API documentation at http://localhost:8000/docs

### Troubleshooting

#### Common Issues

1. **Python package installation fails**
   - Ensure you have the latest pip: `pip install --upgrade pip`
   - Try installing with `--no-cache-dir` flag

2. **Database connection errors**
   - Check that the `data/` directory exists and is writable
   - Verify SQLite is installed: `sqlite3 --version`

3. **API key authentication failures**
   - Verify your API keys are correctly set in `.env`
   - Check provider-specific requirements (some need organization IDs)

4. **Desktop app won't start**
   - Ensure Node.js 18+ is installed: `node --version`
   - Check npm dependencies: `npm list` in desktop_app directory

#### Getting Help

- Check the [docs/](docs/) directory for detailed documentation
- Review the [troubleshooting guide](docs/troubleshooting.md)
- Open an issue on GitHub with error logs and system information

## Agent Capabilities

### Assistant PM Agent
- **Primary Model**: Gemini 2.5 Pro / Claude 3.5 Sonnet
- **Responsibilities**: Requirement analysis, project planning, story creation, estimation
- **Output**: Structured project plans with epics, stories, and timelines

### UX Designer Agent
- **Primary Model**: Claude 3.5 Sonnet
- **Responsibilities**: Wireframing, user flows, design systems, UI component design
- **Output**: Wireframes, user journey maps, design specifications

### Frontend Developer Agent
- **Primary Model**: GPT-4 / DeepSeek Coder
- **Responsibilities**: React component development, CSS styling, API integration
- **Output**: Production-ready React/TypeScript code with tests

### Backend Developer Agent
- **Primary Model**: GPT-4 / CodeLlama 70B
- **Responsibilities**: API design, database schema, authentication, business logic
- **Output**: FastAPI/Flask endpoints, database migrations, authentication systems

### QA Engineer Agent
- **Primary Model**: Mixtral 8x7B / Claude 3 Haiku
- **Responsibilities**: Test planning, test case generation, code review, bug reporting
- **Output**: Test plans, test cases, bug reports, quality assessments

## Configuration

### Agent Configuration (`config/agents.yaml`)
Configure agent models, capabilities, and system prompts.

### Model Configuration (`config/models.yaml`)
Configure LLM providers, model selection rules, and cost tracking.

### System Settings (`config/settings.yaml`)
Configure server, database, integrations, and feature flags.

## Usage Examples

### Via Slack
```
/user: Build a todo app with user authentication and real-time updates
/bot: I'll create a project plan for that. Give me a moment...
```

### Via Desktop App
1. Open the desktop application
2. Type your request in the chat interface
3. Review and approve the generated plan
4. Monitor progress in the dashboard
5. Receive notifications when tasks are completed

### Via API
```bash
curl -X POST http://localhost:8000/api/requests \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Create a weather dashboard",
    "source": "api"
  }'
```

## Development

### Setting Up Development Environment
```bash
./scripts/setup.sh
source venv/bin/activate
pre-commit install
```

### Running Tests
```bash
./scripts/run_tests.sh
# or
pytest tests/ --cov=orchestrator --cov-report=html
```

### Code Style
- Python: Black, Flake8, MyPy
- TypeScript/JavaScript: ESLint, Prettier
- Pre-commit hooks for automatic formatting

## Deployment

### Production Deployment
```bash
./scripts/build.sh
./scripts/deploy.sh
```

### Docker Deployment
```bash
docker build -t multi-agent-orchestrator .
docker run -p 8000:8000 multi-agent-orchestrator
```

## Monitoring and Observability

- **Metrics**: Prometheus endpoint at `/metrics`
- **Logging**: Structured JSON logs with rotation
- **Tracing**: OpenTelemetry integration
- **Alerts**: Slack/email alerts for critical issues

## Cost Management

The system includes built-in cost tracking:
- Per-agent cost tracking
- Monthly budget limits
- Automatic model switching for cost optimization
- Detailed cost reports

## Roadmap

### Phase 1: Foundation (Current)
- Basic orchestrator core
- Mock agent implementations
- CLI interface

### Phase 2: Core Orchestration
- PM agent integration
- Planning and specification modules
- User validation workflow

### Phase 3: Specialized Agents
- UX Designer agent integration
- Frontend/Backend developer agents
- QA agent integration

### Phase 4: Interfaces
- Slack webhook integration
- Desktop application
- Kanban board integration

### Phase 5: Polish & Deployment
- Error handling and retry logic
- Monitoring and logging
- Production deployment

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

See [CONTRIBUTING.md](docs/contributing.md) for detailed guidelines.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

- Documentation: [docs/](docs/)
- Issue Tracker: GitHub Issues
- Discussions: GitHub Discussions
- Email: team@example.com

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Desktop app with [Electron](https://www.electronjs.org/)
- Agent coordination inspired by [code_puppy](https://github.com/code-puppy)
- LLM integrations with OpenAI, Anthropic, Google, and others