"""
Configuration management for AI Incident Analyzer
Supports multiple LLM providers and observability tools
"""
import os
from typing import Literal, Optional
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

LLMProvider = Literal["claude", "openai"]
ClaudeModel = Literal[
    "claude-3-haiku-20240307", 
    "claude-3-sonnet-20240229", 
    "claude-3-opus-20240229",
    "claude-3-5-sonnet-20241022",
    "claude-sonnet-4-20250514"
]
OpenAIModel = Literal[
    "gpt-4o",
    "gpt-4o-mini", 
    "gpt-4-turbo",
    "gpt-3.5-turbo"
]

class LLMConfig(BaseModel):
    """LLM configuration settings"""
    provider: LLMProvider = "claude"
    
    # Claude settings
    anthropic_api_key: Optional[str] = None
    claude_model: ClaudeModel = "claude-3-haiku-20240307"
    
    # OpenAI settings
    openai_api_key: Optional[str] = None
    openai_model: OpenAIModel = "gpt-4o-mini"
    
    # General LLM settings
    temperature: float = 0.1
    max_tokens: int = 1500  # Reduced for faster responses
    timeout: int = 45  # Reduced timeout for quicker failures

class LangSmithConfig(BaseModel):
    """LangSmith observability configuration"""
    enabled: bool = False
    api_key: Optional[str] = None
    endpoint: str = "https://api.smith.langchain.com"
    project: str = "ai-incident-analyzer"
    enable_feedback: bool = True
    enable_metrics: bool = True

class AppConfig(BaseModel):
    """Main application configuration"""
    llm: LLMConfig
    langsmith: LangSmithConfig
    
    # Database
    database_url: str = "sqlite:///./incidents.db"
    
    # API
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

def load_config() -> AppConfig:
    """Load configuration from environment variables"""
    
    # LLM Configuration
    llm_config = LLMConfig(
        provider=os.getenv("DEFAULT_LLM_PROVIDER", "claude"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        claude_model=os.getenv("CLAUDE_MODEL", "claude-3-haiku-20240307"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
        max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
        timeout=int(os.getenv("LLM_TIMEOUT", "120"))
    )
    
    # LangSmith Configuration
    langsmith_enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    langsmith_config = LangSmithConfig(
        enabled=langsmith_enabled,
        api_key=os.getenv("LANGCHAIN_API_KEY"),
        endpoint=os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com"),
        project=os.getenv("LANGCHAIN_PROJECT", "ai-incident-analyzer"),
        enable_feedback=os.getenv("LANGSMITH_ENABLE_FEEDBACK", "true").lower() == "true",
        enable_metrics=os.getenv("LANGSMITH_ENABLE_METRICS", "true").lower() == "true"
    )
    
    # Main configuration
    return AppConfig(
        llm=llm_config,
        langsmith=langsmith_config,
        database_url=os.getenv("DATABASE_URL", "sqlite:///./incidents.db"),
        cors_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    )

def setup_langsmith(config: LangSmithConfig) -> None:
    """Setup LangSmith tracing and monitoring"""
    if not config.enabled or not config.api_key:
        print("LangSmith tracing disabled or API key not provided")
        return
    
    try:
        # Set environment variables for LangSmith
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_ENDPOINT"] = config.endpoint
        os.environ["LANGCHAIN_API_KEY"] = config.api_key
        os.environ["LANGCHAIN_PROJECT"] = config.project
        
        print(f"✅ LangSmith tracing enabled for project: {config.project}")
        print(f"📊 Metrics enabled: {config.enable_metrics}")
        print(f"💬 Feedback enabled: {config.enable_feedback}")
        
    except Exception as e:
        print(f"❌ Failed to setup LangSmith: {e}")

# Global configuration instance
config = load_config()

# Setup LangSmith on import
setup_langsmith(config.langsmith)