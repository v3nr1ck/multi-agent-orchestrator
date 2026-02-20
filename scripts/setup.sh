#!/bin/bash

# Multi-Agent Orchestrator Setup Script
# This script sets up the development environment for the multi-agent orchestrator.

set -e  # Exit on error
set -u  # Treat unset variables as errors

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $*"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $*"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $*"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $*" >&2
}

# Check if running as root
check_root() {
    if [[ $EUID -eq 0 ]]; then
        log_warning "Running as root is not recommended for development setup."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log_info "Exiting..."
            exit 1
        fi
    fi
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Python version
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        log_info "Python $PYTHON_VERSION found"
        
        # Check Python version >= 3.9
        if [[ $(printf '%s\n' "3.9" "$(echo $PYTHON_VERSION | cut -d'.' -f1-2)" | sort -V | head -n1) == "3.9" ]]; then
            log_success "Python version >= 3.9"
        else
            log_error "Python 3.9 or higher is required"
            exit 1
        fi
    else
        log_error "Python 3 not found. Please install Python 3.9 or higher."
        exit 1
    fi
    
    # Check pip
    if command -v pip3 &> /dev/null; then
        log_success "pip3 found"
    else
        log_warning "pip3 not found. Installing..."
        python3 -m ensurepip --upgrade
    fi
    
    # Check Node.js (for desktop app)
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version | cut -d'v' -f2)
        log_info "Node.js $NODE_VERSION found"
    else
        log_warning "Node.js not found. Desktop app development will not be available."
    fi
    
    # Check git
    if command -v git &> /dev/null; then
        log_success "git found"
    else
        log_error "git not found. Please install git."
        exit 1
    fi
}

# Create virtual environment
create_venv() {
    log_info "Creating Python virtual environment..."
    
    if [[ ! -d "venv" ]]; then
        python3 -m venv venv
        log_success "Virtual environment created"
    else
        log_warning "Virtual environment already exists"
    fi
}

# Activate virtual environment
activate_venv() {
    log_info "Activating virtual environment..."
    
    if [[ -f "venv/bin/activate" ]]; then
        source venv/bin/activate
        log_success "Virtual environment activated"
    else
        log_error "Virtual environment activation script not found"
        exit 1
    fi
}

# Install Python dependencies
install_python_deps() {
    log_info "Installing Python dependencies..."
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install dependencies
    if [[ -f "requirements.txt" ]]; then
        pip install -r requirements.txt
    else
        log_warning "requirements.txt not found. Installing common dependencies..."
        pip install fastapi uvicorn sqlalchemy pydantic pytest pytest-asyncio
    fi
    
    # Install development dependencies
    pip install black flake8 mypy pre-commit
    
    log_success "Python dependencies installed"
}

# Install Node.js dependencies (for desktop app)
install_node_deps() {
    if [[ -d "desktop_app" ]] && command -v npm &> /dev/null; then
        log_info "Installing Node.js dependencies for desktop app..."
        
        cd desktop_app
        npm install
        cd ..
        
        log_success "Node.js dependencies installed"
    else
        log_warning "Skipping Node.js dependencies (desktop_app directory or npm not found)"
    fi
}

# Setup pre-commit hooks
setup_pre_commit() {
    log_info "Setting up pre-commit hooks..."
    
    if command -v pre-commit &> /dev/null; then
        pre-commit install
        log_success "Pre-commit hooks installed"
    else
        log_warning "pre-commit not installed. Skipping..."
    fi
}

# Create configuration files
create_config_files() {
    log_info "Creating configuration files..."
    
    # Create .env file from template if it doesn't exist
    if [[ ! -f ".env" ]] && [[ -f ".env.example" ]]; then
        cp .env.example .env
        log_warning "Created .env file from template. Please update with your actual values."
    fi
    
    # Create data directory
    mkdir -p data
    mkdir -p logs
    mkdir -p temp
    
    log_success "Configuration files created"
}

# Run initial tests
run_initial_tests() {
    log_info "Running initial tests..."
    
    if [[ -d "tests" ]]; then
        python -m pytest tests/unit/ -v --tb=short || {
            log_warning "Some tests failed. This is normal for initial setup."
        }
    else
        log_warning "Tests directory not found. Skipping tests."
    fi
}

# Print setup summary
print_summary() {
    log_success "Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Update .env file with your API keys and configuration"
    echo "2. Activate the virtual environment: source venv/bin/activate"
    echo "3. Start the development server: python -m uvicorn orchestrator.main:app --reload"
    echo "4. Open http://localhost:8000/docs to view the API documentation"
    echo ""
    echo "For more information, see the README.md file."
}

# Main setup function
main() {
    log_info "Starting Multi-Agent Orchestrator setup..."
    
    # Get script directory
    SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
    PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
    
    cd "$PROJECT_DIR"
    
    log_info "Project directory: $PROJECT_DIR"
    
    # Run setup steps
    check_root
    check_prerequisites
    create_venv
    activate_venv
    install_python_deps
    install_node_deps
    setup_pre_commit
    create_config_files
    run_initial_tests
    print_summary
}

# Run main function
main "$@"