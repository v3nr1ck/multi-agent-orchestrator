#!/usr/bin/env python3
"""
Database initialization script for the Multi-Agent Orchestrator.
Creates SQLite database with required tables and initial data.
"""

import os
import sys
import sqlite3
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator.core.state_manager import StateManager
from orchestrator.models.request import UserRequest
from orchestrator.models.plan import ProjectPlan
from orchestrator.models.task import Task
from orchestrator.models.agent_config import AgentConfig

def create_database(db_path: str = "data/orchestrator.db") -> None:
    """
    Create SQLite database with all required tables.
    
    Args:
        db_path: Path to SQLite database file
    """
    # Ensure data directory exists
    data_dir = os.path.dirname(db_path)
    if data_dir and not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"Created directory: {data_dir}")
    
    # Create database connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create tables
    print("Creating database tables...")
    
    # User requests table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_requests (
        id TEXT PRIMARY KEY,
        content TEXT NOT NULL,
        source TEXT NOT NULL,
        status TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Project plans table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS project_plans (
        id TEXT PRIMARY KEY,
        request_id TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        epics JSON,
        stories JSON,
        timeline JSON,
        status TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (request_id) REFERENCES user_requests (id)
    )
    """)
    
    # Tasks table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id TEXT PRIMARY KEY,
        plan_id TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        agent_type TEXT NOT NULL,
        status TEXT NOT NULL,
        priority INTEGER DEFAULT 1,
        estimated_hours REAL,
        actual_hours REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        FOREIGN KEY (plan_id) REFERENCES project_plans (id)
    )
    """)
    
    # Agent configurations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agent_configs (
        id TEXT PRIMARY KEY,
        agent_type TEXT NOT NULL UNIQUE,
        model_provider TEXT NOT NULL,
        model_name TEXT NOT NULL,
        system_prompt TEXT,
        temperature REAL DEFAULT 0.7,
        max_tokens INTEGER DEFAULT 2000,
        enabled BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Agent sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agent_sessions (
        id TEXT PRIMARY KEY,
        agent_type TEXT NOT NULL,
        task_id TEXT,
        status TEXT NOT NULL,
        input_data TEXT,
        output_data TEXT,
        error_message TEXT,
        started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completed_at TIMESTAMP,
        FOREIGN KEY (task_id) REFERENCES tasks (id)
    )
    """)
    
    # Cost tracking table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cost_tracking (
        id TEXT PRIMARY KEY,
        agent_type TEXT NOT NULL,
        model_provider TEXT NOT NULL,
        model_name TEXT NOT NULL,
        input_tokens INTEGER,
        output_tokens INTEGER,
        cost_usd REAL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Insert default agent configurations
    print("Inserting default agent configurations...")
    default_agents = [
        ("pm", "google", "gemini-2.0-flash", "You are a Project Manager AI assistant...", 0.7, 2000),
        ("ux", "anthropic", "claude-3-5-sonnet", "You are a UX Designer AI assistant...", 0.7, 2000),
        ("frontend", "openai", "gpt-4", "You are a Frontend Developer AI assistant...", 0.7, 2000),
        ("backend", "openai", "gpt-4", "You are a Backend Developer AI assistant...", 0.7, 2000),
        ("qa", "anthropic", "claude-3-haiku", "You are a QA Engineer AI assistant...", 0.7, 2000),
    ]
    
    for agent_type, provider, model, prompt, temp, tokens in default_agents:
        cursor.execute("""
        INSERT OR REPLACE INTO agent_configs 
        (id, agent_type, model_provider, model_name, system_prompt, temperature, max_tokens, enabled)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"{agent_type}_default",
            agent_type,
            provider,
            model,
            prompt,
            temp,
            tokens,
            1
        ))
    
    # Create indexes
    print("Creating indexes...")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_requests_status ON user_requests(status)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_agent_type ON tasks(agent_type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_agent_type ON agent_sessions(agent_type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cost_tracking_timestamp ON cost_tracking(timestamp)")
    
    # Commit changes
    conn.commit()
    
    # Verify table creation
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print(f"\nDatabase created successfully at: {db_path}")
    print(f"Created {len(tables)} tables:")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Count records in each table
    print("\nRecord counts:")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"  - {table[0]}: {count} records")
    
    conn.close()
    
    # Initialize StateManager to verify it works
    print("\nTesting StateManager integration...")
    try:
        state_manager = StateManager(db_path)
        print("✓ StateManager initialized successfully")
        
        # Test basic operations
        test_request = UserRequest(
            id="test_request_001",
            content="Test request for database initialization",
            source="system"
        )
        
        # This would normally save to database, but we'll just verify the model
        print(f"✓ Test request model created: {test_request.id}")
        
    except Exception as e:
        print(f"✗ StateManager test failed: {e}")
        sys.exit(1)

def main():
    """Main entry point for database initialization."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Initialize Multi-Agent Orchestrator database")
    parser.add_argument(
        "--db-path",
        default="data/orchestrator.db",
        help="Path to SQLite database file (default: data/orchestrator.db)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force recreation of database (WARNING: deletes existing data)"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Multi-Agent Orchestrator Database Initialization")
    print("=" * 60)
    
    # Check if database already exists
    if os.path.exists(args.db_path):
        if args.force:
            print(f"WARNING: Deleting existing database at {args.db_path}")
            os.remove(args.db_path)
        else:
            print(f"Database already exists at {args.db_path}")
            print("Use --force to recreate it (WARNING: deletes all data)")
            return
    
    try:
        create_database(args.db_path)
        print("\n" + "=" * 60)
        print("Database initialization completed successfully!")
        print("=" * 60)
    except Exception as e:
        print(f"\nError during database initialization: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()