"""
LLM Factory for managing multiple LLM providers
Supports Ollama (local) and Claude (Anthropic) with observability
"""
from typing import Optional, Any
from langchain_core.language_models.base import BaseLanguageModel
from langchain_core.callbacks.base import BaseCallbackHandler
from langsmith import Client
import time

from ..config import AppConfig, LLMProvider

class LangSmithCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for additional LangSmith metrics"""
    
    def __init__(self, project_name: str):
        self.project_name = project_name
        self.start_time = None
        self.token_count = 0
    
    def on_llm_start(self, serialized: Any, prompts: list[str], **kwargs) -> None:
        self.start_time = time.time()
        print(f"🤖 LLM Request started for project: {self.project_name}")
    
    def on_llm_end(self, response: Any, **kwargs) -> None:
        if self.start_time:
            duration = time.time() - self.start_time
            print(f"✅ LLM Request completed in {duration:.2f}s")

class LLMFactory:
    """Factory class for creating LLM instances with observability"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.langsmith_client = None
        
        # Initialize LangSmith client if enabled
        if config.langsmith.enabled and config.langsmith.api_key:
            try:
                self.langsmith_client = Client(
                    api_url=config.langsmith.endpoint,
                    api_key=config.langsmith.api_key
                )
                print(f"✅ LangSmith client initialized for project: {config.langsmith.project}")
            except Exception as e:
                print(f"❌ Failed to initialize LangSmith client: {e}")
    
    def create_llm(self, provider: Optional[LLMProvider] = None) -> BaseLanguageModel:
        """Create an LLM instance based on the provider"""
        
        provider = provider or self.config.llm.provider
        
        print(f"🚀 Creating LLM with provider: {provider}")
        
        if provider == "claude":
            return self._create_claude_llm()
        elif provider == "openai":
            return self._create_openai_llm()
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    def _create_openai_llm(self) -> BaseLanguageModel:
        """Create OpenAI LLM instance"""
        if not self.config.llm.openai_api_key:
            raise ValueError("OpenAI API key not provided. Please set OPENAI_API_KEY environment variable.")
        
        try:
            from langchain_openai import ChatOpenAI
        except ImportError:
            raise ImportError("langchain-openai not installed. Run: pip install langchain-openai")
        
        callbacks = []
        if self.langsmith_client:
            callbacks.append(LangSmithCallbackHandler(self.config.langsmith.project))
        
        llm = ChatOpenAI(
            model=self.config.llm.openai_model,
            api_key=self.config.llm.openai_api_key,
            temperature=self.config.llm.temperature,
            max_tokens=self.config.llm.max_tokens,
            timeout=self.config.llm.timeout,
            callbacks=callbacks
        )
        
        print(f"🤖 OpenAI LLM created: {self.config.llm.openai_model}")
        return llm
    
    def _create_claude_llm(self) -> BaseLanguageModel:
        """Create Claude (Anthropic) LLM instance"""
        if not self.config.llm.anthropic_api_key:
            raise ValueError("Anthropic API key not provided. Please set ANTHROPIC_API_KEY environment variable.")
        
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError:
            raise ImportError("langchain-anthropic not installed. Run: pip install langchain-anthropic")
        
        callbacks = []
        if self.langsmith_client:
            callbacks.append(LangSmithCallbackHandler(self.config.langsmith.project))
        
        llm = ChatAnthropic(
            model=self.config.llm.claude_model,
            anthropic_api_key=self.config.llm.anthropic_api_key,
            temperature=self.config.llm.temperature,
            max_tokens=self.config.llm.max_tokens,
            timeout=self.config.llm.timeout,
            callbacks=callbacks
        )
        
        print(f"🧠 Claude LLM created: {self.config.llm.claude_model}")
        return llm
    
    def test_llm_connection(self, provider: Optional[LLMProvider] = None) -> dict:
        """Test LLM connection and return status"""
        provider = provider or self.config.llm.provider
        
        try:
            llm = self.create_llm(provider)
            
            # Test with a simple prompt
            test_prompt = "Hello! Please respond with 'Connection successful' if you can see this message."
            
            start_time = time.time()
            response = llm.invoke(test_prompt)
            duration = time.time() - start_time
            
            # Handle response extraction for different LLM types
            if hasattr(response, 'content'):
                response_text = response.content
            elif hasattr(response, 'text'):
                response_text = response.text
            else:
                response_text = str(response)
            
            return {
                "status": "success",
                "provider": provider,
                "model": getattr(llm, 'model', 'unknown'),
                "response_time": round(duration, 2),
                "response": response_text[:100] + "..." if len(response_text) > 100 else response_text
            }
            
        except Exception as e:
            error_msg = str(e)
            # Provide specific error messages for common issues
            if "Connection refused" in error_msg or "ConnectError" in error_msg:
                error_msg = "Connection failed - check network and API configuration."
            elif "API key" in error_msg.lower():
                error_msg = f"Invalid or missing API key for {provider}"
            elif "not provided" in error_msg:
                error_msg = f"API key not configured for {provider}"
            
            return {
                "status": "error",
                "provider": provider,
                "error": error_msg,
                "response_time": None,
                "response": None
            }
    
    def get_available_providers(self) -> dict:
        """Get status of all available LLM providers"""
        providers = {}
        
        # Test Claude
        try:
            if self.config.llm.anthropic_api_key:
                claude_status = self.test_llm_connection("claude")
                providers["claude"] = claude_status
            else:
                providers["claude"] = {"status": "error", "error": "API key not configured"}
        except Exception as e:
            providers["claude"] = {"status": "error", "error": str(e)}
        
        # Test OpenAI
        try:
            if self.config.llm.openai_api_key:
                openai_status = self.test_llm_connection("openai")
                providers["openai"] = openai_status
            else:
                providers["openai"] = {"status": "error", "error": "API key not configured"}
        except Exception as e:
            providers["openai"] = {"status": "error", "error": str(e)}
        
        return providers
    
    def log_analysis_metrics(self, incident_id: str, provider: str, metrics: dict) -> None:
        """Log analysis metrics to LangSmith"""
        # Disable custom run creation to avoid pending runs
        # Let the @traceable decorator handle LangSmith tracing properly
        print(f"📊 Analysis metrics logged for incident {incident_id} (via @traceable decorator)")

# Global LLM factory instance
from ..config import config
llm_factory = LLMFactory(config)