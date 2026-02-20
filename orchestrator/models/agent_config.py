"""
Agent configuration models.
"""

from typing import Dict, Any, List, Optional
from enum import Enum
from pydantic import BaseModel, Field, validator


class AgentType(Enum):
    """Type of agent."""
    PROJECT_MANAGER = "project_manager"
    UX_DESIGNER = "ux_designer"
    FRONTEND_DEVELOPER = "frontend_developer"
    BACKEND_DEVELOPER = "backend_developer"
    QA_ENGINEER = "qa_engineer"


class ModelProvider(Enum):
    """LLM model provider."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    META = "meta"
    MISTRAL = "mistral"
    DEEPSEEK = "deepseek"
    LOCAL = "local"


class ModelConfig(BaseModel):
    """Configuration for an LLM model."""
    
    provider: ModelProvider = Field(..., description="Model provider")
    model_name: str = Field(..., description="Model name (e.g., gpt-4, claude-3)")
    temperature: float = Field(default=0.7, description="Temperature (0.0 to 2.0)")
    max_tokens: Optional[int] = Field(None, description="Maximum tokens to generate")
    top_p: float = Field(default=1.0, description="Top-p sampling parameter")
    frequency_penalty: float = Field(default=0.0, description="Frequency penalty")
    presence_penalty: float = Field(default=0.0, description="Presence penalty")
    stop_sequences: List[str] = Field(default_factory=list, description="Stop sequences")
    
    @validator('temperature')
    def validate_temperature(cls, v):
        """Validate temperature range."""
        if v < 0.0 or v > 2.0:
            raise ValueError('Temperature must be between 0.0 and 2.0')
        return v
        
    @validator('top_p')
    def validate_top_p(cls, v):
        """Validate top-p range."""
        if v < 0.0 or v > 1.0:
            raise ValueError('Top-p must be between 0.0 and 1.0')
        return v
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        schema_extra = {
            "example": {
                "provider": "openai",
                "model_name": "gpt-4",
                "temperature": 0.7,
                "max_tokens": 4000,
                "top_p": 1.0,
                "frequency_penalty": 0.0,
                "presence_penalty": 0.0,
                "stop_sequences": []
            }
        }


class AgentCapability(BaseModel):
    """Model for agent capabilities."""
    
    name: str = Field(..., description="Capability name")
    description: str = Field(..., description="Capability description")
    enabled: bool = Field(default=True, description="Whether capability is enabled")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Capability parameters")
    
    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "name": "react_development",
                "description": "Develop React components and applications",
                "enabled": True,
                "parameters": {
                    "frameworks": ["React", "Next.js"],
                    "styling": ["Tailwind CSS", "styled-components"]
                }
            }
        }


class AgentConfig(BaseModel):
    """Configuration for an agent."""
    
    agent_id: str = Field(..., description="Unique agent ID")
    agent_type: AgentType = Field(..., description="Agent type")
    name: str = Field(..., description="Agent name")
    description: str = Field(..., description="Agent description")
    model_config: ModelConfig = Field(..., description="Model configuration")
    capabilities: List[AgentCapability] = Field(default_factory=list, description="Agent capabilities")
    system_prompt: Optional[str] = Field(None, description="System prompt for the agent")
    cost_per_token: Optional[float] = Field(None, description="Cost per token (if applicable)")
    rate_limit: Optional[int] = Field(None, description="Rate limit in requests per minute")
    enabled: bool = Field(default=True, description="Whether agent is enabled")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @validator('agent_id')
    def validate_agent_id(cls, v):
        """Validate agent ID format."""
        if not v or len(v) < 3:
            raise ValueError('Agent ID must be at least 3 characters')
        return v
        
    def get_capability(self, name: str) -> Optional[AgentCapability]:
        """Get a capability by name."""
        for capability in self.capabilities:
            if capability.name == name:
                return capability
        return None
        
    def has_capability(self, name: str) -> bool:
        """Check if agent has a specific capability."""
        return any(cap.name == name and cap.enabled for cap in self.capabilities)
        
    class Config:
        """Pydantic config."""
        use_enum_values = True
        schema_extra = {
            "example": {
                "agent_id": "frontend_agent_001",
                "agent_type": "frontend_developer",
                "name": "React Specialist",
                "description": "Frontend developer specializing in React and TypeScript",
                "model_config": {
                    "provider": "openai",
                    "model_name": "gpt-4",
                    "temperature": 0.7
                },
                "capabilities": [
                    {
                        "name": "react_development",
                        "description": "Develop React components",
                        "enabled": True
                    }
                ],
                "system_prompt": "You are a frontend developer specializing in React...",
                "enabled": True
            }
        }


class AgentPoolConfig(BaseModel):
    """Configuration for an agent pool."""
    
    pool_id: str = Field(..., description="Pool ID")
    agent_type: AgentType = Field(..., description="Type of agents in pool")
    min_agents: int = Field(default=1, description="Minimum number of agents")
    max_agents: int = Field(default=5, description="Maximum number of agents")
    agent_configs: List[AgentConfig] = Field(default_factory=list, description="Agent configurations")
    load_balancing: str = Field(default="round_robin", description="Load balancing strategy")
    auto_scaling: bool = Field(default=False, description="Whether to auto-scale")
    scaling_rules: Dict[str, Any] = Field(default_factory=dict, description="Auto-scaling rules")
    
    @validator('min_agents')
    def validate_min_agents(cls, v):
        """Validate minimum agents."""
        if v < 0:
            raise ValueError('Minimum agents cannot be negative')
        return v
        
    @validator('max_agents')
    def validate_max_agents(cls, v, values):
        """Validate maximum agents."""
        if 'min_agents' in values and v < values['min_agents']:
            raise ValueError('Maximum agents cannot be less than minimum agents')
        return v
        
    @property
    def current_agents(self) -> int:
        """Get current number of agents."""
        return len(self.agent_configs)
        
    @property
    def available_agents(self) -> List[AgentConfig]:
        """Get available (enabled) agents."""
        return [agent for agent in self.agent_configs if agent.enabled]
        
    class Config:
        """Pydantic config."""
        use_enum_values = True


class CostTrackingConfig(BaseModel):
    """Configuration for cost tracking."""
    
    enabled: bool = Field(default=True, description="Whether cost tracking is enabled")
    budget_limit: Optional[float] = Field(None, description="Monthly budget limit")
    alert_threshold: float = Field(default=0.8, description="Alert threshold (0.0 to 1.0)")
    track_per_agent: bool = Field(default=True, description="Track costs per agent")
    track_per_project: bool = Field(default=True, description="Track costs per project")
    currency: str = Field(default="USD", description="Currency for costs")
    
    @validator('alert_threshold')
    def validate_alert_threshold(cls, v):
        """Validate alert threshold."""
        if v < 0.0 or v > 1.0:
            raise ValueError('Alert threshold must be between 0.0 and 1.0')
        return v
        
    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "enabled": True,
                "budget_limit": 1000.0,
                "alert_threshold": 0.8,
                "track_per_agent": True,
                "track_per_project": True,
                "currency": "USD"
            }
        }


class AgentSystemConfig(BaseModel):
    """Overall agent system configuration."""
    
    agent_pools: Dict[AgentType, AgentPoolConfig] = Field(default_factory=dict, description="Agent pools by type")
    cost_tracking: CostTrackingConfig = Field(default_factory=CostTrackingConfig, description="Cost tracking config")
    default_timeout: int = Field(default=300, description="Default timeout in seconds")
    retry_policy: Dict[str, Any] = Field(default_factory=dict, description="Retry policy")
    logging_level: str = Field(default="INFO", description="Logging level")
    
    def get_agent_pool(self, agent_type: AgentType) -> Optional[AgentPoolConfig]:
        """Get agent pool for a specific type."""
        return self.agent_pools.get(agent_type)
        
    def get_available_agents(self, agent_type: AgentType) -> List[AgentConfig]:
        """Get available agents of a specific type."""
        pool = self.get_agent_pool(agent_type)
        if pool:
            return pool.available_agents
        return []
        
    class Config:
        """Pydantic config."""
        use_enum_values = True