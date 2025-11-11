"""Configuration management for Pattern Engine."""

import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ValidationError, ConfigDict
from dotenv import load_dotenv

# Load environment variables from .env file
dotenv_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=dotenv_path)


class LLMConfig(BaseModel):
    """LLM configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    base_url: str
    api_key: str
    model_name: str
    temperature: float = 0.3
    max_tokens: int = 2000


class StorageConfig(BaseModel):
    """Storage paths configuration (Pure Neo4j mode - minimal file storage)."""
    model_config = ConfigDict(protected_namespaces=())
    
    decisions_output_path: str = "outputs/decisions"
    processed_output_path: str = "outputs/processed_payments.json"


class DataGenerationConfig(BaseModel):
    """Data generation configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    num_historical_payments: int = 150
    num_new_payments: int = 30
    error_rate: float = 0.4
    success_rate: float = 0.9


class PatternLearningConfig(BaseModel):
    """Pattern learning configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    min_support: int = 3
    min_success_rate: float = 0.7
    confidence_boost: float = 0.1


class PatternMatchingConfig(BaseModel):
    """Pattern matching configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    confidence_threshold: float = 0.7
    min_success_rate: float = 0.8


class SimulatorConfig(BaseModel):
    """Payment system simulator configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    success_rate: float = 0.95


class AgentPromptsConfig(BaseModel):
    """Agent system prompts configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    pattern_learner: str
    pattern_matcher: str
    action_executor: str
    anomaly_detector: str  # NEW


class Neo4jConfig(BaseModel):
    """Neo4j graph database configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    uri: str = "bolt://localhost:7687"
    username: str = "neo4j"
    password: str
    database: str = "neo4j"


class AppConfig(BaseModel):
    """Main application configuration."""
    model_config = ConfigDict(protected_namespaces=())
    
    debug: bool = False
    log_level: str = "INFO"
    llm: LLMConfig
    storage: StorageConfig
    data_generation: DataGenerationConfig
    pattern_learning: PatternLearningConfig
    pattern_matching: PatternMatchingConfig
    simulator: SimulatorConfig
    agent_prompts: AgentPromptsConfig
    neo4j: Neo4jConfig
    
    @staticmethod
    def _env_override(cfg: "AppConfig") -> "AppConfig":
        """Override config values with environment variables if present."""
        # Debug and logging
        cfg.debug = os.getenv("DEBUG", "false").lower() == "true"
        cfg.log_level = os.getenv("LOG_LEVEL", cfg.log_level)
        
        # LLM configuration
        cfg.llm.base_url = os.getenv("OPENAI_API_BASE", cfg.llm.base_url).rstrip("/")
        cfg.llm.api_key = os.getenv("OPENAI_API_KEY", cfg.llm.api_key)
        cfg.llm.model_name = os.getenv("MODEL_NAME", cfg.llm.model_name)
        
        if os.getenv("LLM_TEMPERATURE"):
            cfg.llm.temperature = float(os.getenv("LLM_TEMPERATURE"))
        if os.getenv("LLM_MAX_TOKENS"):
            cfg.llm.max_tokens = int(os.getenv("LLM_MAX_TOKENS"))
        
        # Storage paths (Pure Neo4j mode - minimal overrides)
        # All data is now in Neo4j, only output paths can be overridden
        
        # Pattern matching configuration
        if os.getenv("CONFIDENCE_THRESHOLD"):
            cfg.pattern_matching.confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD"))
        
        # Neo4j configuration
        cfg.neo4j.uri = os.getenv("NEO4J_URI", cfg.neo4j.uri)
        cfg.neo4j.username = os.getenv("NEO4J_USERNAME", cfg.neo4j.username)
        if os.getenv("NEO4J_PASSWORD"):
            cfg.neo4j.password = os.getenv("NEO4J_PASSWORD")
        cfg.neo4j.database = os.getenv("NEO4J_DATABASE", cfg.neo4j.database)
        
        return cfg
    
    @classmethod
    def load(cls, path: Optional[str] = None) -> "AppConfig":
        """Load configuration from YAML file, then apply environment variable overrides."""
        if path is None:
            possible_paths = [
                os.getenv("CONFIG_PATH"),
                os.path.join(os.path.dirname(__file__), "config.yaml"),
                os.path.join(os.getcwd(), "src", "utils", "config.yaml"),
                os.path.join(os.getcwd(), "config.yaml"),
                "config.yaml"
            ]
            
            path = None
            for p in possible_paths:
                if p and os.path.exists(p):
                    path = p
                    break
        
        if not path or not os.path.exists(path):
            raise RuntimeError(f"Config file not found. Tried locations: {possible_paths}")
        
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        if not data:
            raise RuntimeError(f"Config file is empty at {path}")
        
        try:
            cfg = cls(**data)
        except ValidationError as e:
            raise RuntimeError(f"Invalid config at {path}: {e}")
        
        return cls._env_override(cfg)


# Singleton instance
_config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """Get the singleton config instance."""
    global _config
    if _config is None:
        _config = AppConfig.load()
    return _config


def get_llm(temperature: Optional[float] = None, max_tokens: Optional[int] = None):
    """Get properly configured LLM instance.
    
    Args:
        temperature: Override temperature (uses config default if None)
        max_tokens: Override max_tokens (uses config default if None)
    
    Returns:
        ChatOpenAI: Configured LLM instance
    """
    from langchain_openai import ChatOpenAI
    
    config = get_config()
    
    return ChatOpenAI(
        base_url=config.llm.base_url,
        api_key=config.llm.api_key,
        model=config.llm.model_name,
        temperature=temperature if temperature is not None else config.llm.temperature,
        max_tokens=max_tokens if max_tokens is not None else config.llm.max_tokens,
    )


def get_learner_llm():
    """Get LLM configured for pattern learning (slightly higher temp for creativity)."""
    config = get_config()
    return get_llm(temperature=config.llm.temperature, max_tokens=config.llm.max_tokens)


def get_matcher_llm():
    """Get LLM configured for pattern matching (low temp for consistency)."""
    return get_llm(temperature=0.1, max_tokens=1500)


def get_executor_llm():
    """Get LLM configured for action execution (very low temp for precision)."""
    return get_llm(temperature=0.1, max_tokens=1500)

