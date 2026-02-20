# Scripts

This directory contains utility scripts for the multi-agent orchestrator.

## Script Categories

### Setup Scripts
- `setup.sh` - Initial setup and installation
- `install_dependencies.sh` - Install system dependencies
- `configure_environment.sh` - Configure environment variables

### Development Scripts
- `dev_server.sh` - Start development server
- `run_tests.sh` - Run test suite
- `lint_code.sh` - Lint and format code
- `generate_docs.sh` - Generate documentation

### Deployment Scripts
- `build.sh` - Build application for deployment
- `deploy.sh` - Deploy to production
- `rollback.sh` - Rollback to previous version
- `health_check.sh` - Check system health

### Maintenance Scripts
- `backup.sh` - Backup database and configurations
- `cleanup.sh` - Clean up temporary files
- `monitor.sh` - Monitor system performance
- `update.sh` - Update dependencies and system

### Agent Management Scripts
- `start_agents.sh` - Start all agents
- `stop_agents.sh` - Stop all agents
- `restart_agents.sh` - Restart agents
- `agent_status.sh` - Check agent status

## Usage

### Setup Script
```bash
./scripts/setup.sh
```

### Development
```bash
./scripts/dev_server.sh
./scripts/run_tests.sh
```

### Deployment
```bash
./scripts/build.sh
./scripts/deploy.sh
```

## Script Requirements

### Bash Scripts
- Use `#!/bin/bash` shebang
- Set `set -e` to exit on error
- Use `set -u` to treat unset variables as errors
- Include error handling
- Add comments for complex logic

### Python Scripts
- Use Python 3.9+
- Include type hints
- Add docstrings
- Use logging instead of print
- Handle exceptions gracefully

## Environment Variables

Scripts should read environment variables from:
- `.env` file in project root
- System environment variables
- Configuration files

## Security Considerations

- Never hardcode secrets in scripts
- Use environment variables for sensitive data
- Validate input parameters
- Limit script permissions
- Audit script usage

## Testing Scripts

Test scripts before using in production:
```bash
# Dry run mode
./scripts/deploy.sh --dry-run

# Verbose mode
./scripts/deploy.sh --verbose

# Test with mock data
./scripts/backup.sh --test
```

## Adding New Scripts

1. Create script in appropriate category
2. Add shebang and set options
3. Include usage documentation
4. Add error handling
5. Test thoroughly
6. Update this README

## Common Patterns

### Logging
```bash
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}

log "Starting deployment..."
```

### Error Handling
```bash
error_exit() {
    echo "Error: $1" >&2
    exit 1
}

# Usage
some_command || error_exit "Command failed"
```

### Configuration Loading
```bash
load_config() {
    if [ -f ".env" ]; then
        set -a
        source .env
        set +a
    fi
}
```

## Platform Compatibility

Scripts should work on:
- Linux (Ubuntu/Debian/CentOS)
- macOS
- Windows (via WSL or Git Bash)

Use platform detection:
```bash
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux commands
elif [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS commands
fi
```

## Dependencies

Document script dependencies:
- Required system packages
- Python packages
- External tools
- Minimum versions

## Maintenance

Regularly:
- Update scripts for new features
- Fix compatibility issues
- Improve error handling
- Optimize performance
- Review security