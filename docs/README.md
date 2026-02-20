# Documentation

This directory contains documentation for the multi-agent orchestrator.

## Documentation Structure

```
docs/
├── api/                  # API documentation
│   ├── endpoints.md     # API endpoint reference
│   ├── examples.md      # API usage examples
│   └── schemas.md       # Request/response schemas
├── user_guide/          # User documentation
│   ├── getting_started.md
│   ├── configuration.md
│   ├── workflows.md
│   └── troubleshooting.md
├── developer_guide/     # Developer documentation
│   ├── architecture.md
│   ├── development.md
│   ├── testing.md
│   └── deployment.md
├── agent_guide/         # Agent-specific documentation
│   ├── pm_agent.md
│   ├── ux_agent.md
│   ├── frontend_agent.md
│   ├── backend_agent.md
│   └── qa_agent.md
├── integrations/        # Integration documentation
│   ├── slack.md
│   ├── kanban.md
│   └── code_puppy.md
└── diagrams/            # Architecture diagrams
    ├── system_architecture.png
    ├── workflow_diagram.png
    └── sequence_diagrams/
```

## Documentation Types

### API Documentation
- REST API endpoints
- WebSocket connections
- Authentication and authorization
- Rate limiting
- Error handling

### User Guide
- Installation and setup
- Configuration
- Basic usage
- Advanced features
- Troubleshooting

### Developer Guide
- Architecture overview
- Development setup
- Code organization
- Testing
- Deployment

### Agent Guide
- Agent capabilities
- Configuration options
- Customization
- Performance tuning

## Generating Documentation

### API Documentation
API documentation is automatically generated from code using:
- OpenAPI/Swagger
- FastAPI's automatic documentation
- Custom documentation generators

### Code Documentation
- Use docstrings following Google style
- Generate with Sphinx or pdoc
- Keep documentation close to code

### Diagrams
- Use Mermaid for flowcharts
- Use PlantUML for sequence diagrams
- Use Draw.io for architecture diagrams

## Documentation Standards

### Writing Style
- Use clear, concise language
- Address the reader directly ("you")
- Use active voice
- Include examples for complex concepts
- Link to related documentation

### Formatting
- Use Markdown for all documentation
- Include code blocks with language specification
- Use tables for comparison
- Include screenshots where helpful
- Use callouts for important notes

### Versioning
- Document version compatibility
- Include changelog for API changes
- Mark deprecated features
- Document migration paths

## Building Documentation

### Prerequisites
```bash
pip install sphinx sphinx-rtd-theme
```

### Build HTML Documentation
```bash
cd docs
make html
```

### View Documentation
Open `docs/_build/html/index.html` in a browser.

## Contributing to Documentation

### Guidelines
1. Document new features when they're implemented
2. Update documentation when APIs change
3. Include examples for common use cases
4. Test documentation examples
5. Review documentation changes

### Process
1. Create documentation in the appropriate directory
2. Follow the established style guide
3. Include links to related documentation
4. Submit for review
5. Update as needed based on feedback

## Documentation Tools

### Static Site Generators
- **Sphinx**: Python documentation generator
- **MkDocs**: Markdown-based documentation
- **Docusaurus**: React-based documentation

### Diagram Tools
- **Mermaid**: Text-based diagramming
- **PlantUML**: UML diagramming
- **Draw.io**: Visual diagramming

### API Documentation
- **OpenAPI/Swagger**: API specification
- **FastAPI**: Automatic API docs
- **Postman**: API documentation and testing

## Documentation Review

### Quality Checklist
- [ ] Clear and concise language
- [ ] Accurate technical information
- [ ] Complete examples
- [ ] Proper formatting
- [ ] Working links
- [ ] Updated for current version
- [ ] No spelling or grammar errors

### Review Process
1. Technical accuracy review
2. Editorial review
3. User testing
4. Final approval

## Localization

Documentation is currently available in English only. Future localization plans:
1. Machine translation with human review
2. Community translations
3. Professional translation for key sections