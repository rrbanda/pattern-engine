"""Configuration loader for Streamlit UI - reads from config.yaml."""

import os
from pathlib import Path
from typing import Any, Dict

import yaml
from pydantic import BaseModel, Field


class StreamlitConfig(BaseModel):
    """Streamlit UI configuration."""
    
    api_url: str = Field(default="http://127.0.0.1:2024")
    api_timeout: int = Field(default=300)  # 5 minutes for agent execution
    refresh_interval: int = Field(default=2)  # seconds for polling
    
    # From main config.yaml
    neo4j_uri: str = Field(default="bolt://localhost:7687")
    model_name: str = Field(default="llama-4-scout-17b-16e-w4a16")
    
    # Pattern settings from config.yaml
    pattern_learning_min_support: int = Field(default=3)
    pattern_learning_min_success_rate: float = Field(default=0.7)
    pattern_matching_confidence_threshold: float = Field(default=0.7)
    pattern_matching_min_success_rate: float = Field(default=0.8)


def load_config() -> StreamlitConfig:
    """Load configuration from config.yaml and environment variables."""
    
    # Find config.yaml
    config_path = Path(__file__).parent.parent / "config.yaml"
    
    if not config_path.exists():
        # Return defaults if config not found
        return StreamlitConfig()
    
    # Load YAML
    with open(config_path, 'r') as f:
        config_data = yaml.safe_load(f)
    
    # Build Streamlit config from main config
    streamlit_config = {
        # API settings (from environment or defaults)
        "api_url": os.getenv("PATTERN_ENGINE_API_URL", os.getenv("API_URL", "http://127.0.0.1:2024")),
        "api_timeout": int(os.getenv("API_TIMEOUT", "300")),
        
        # Neo4j settings
        "neo4j_uri": config_data.get("neo4j", {}).get("uri", "bolt://localhost:7687"),
        
        # LLM settings
        "model_name": config_data.get("llm", {}).get("model_name", "llama-4-scout-17b-16e-w4a16"),
        
        # Pattern learning settings
        "pattern_learning_min_support": config_data.get("pattern_learning", {}).get("min_support", 3),
        "pattern_learning_min_success_rate": config_data.get("pattern_learning", {}).get("min_success_rate", 0.7),
        
        # Pattern matching settings
        "pattern_matching_confidence_threshold": config_data.get("pattern_matching", {}).get("confidence_threshold", 0.7),
        "pattern_matching_min_success_rate": config_data.get("pattern_matching", {}).get("min_success_rate", 0.8),
    }
    
    return StreamlitConfig(**streamlit_config)


def get_config() -> StreamlitConfig:
    """Get or create cached configuration."""
    import streamlit as st
    
    if 'config' not in st.session_state:
        st.session_state.config = load_config()
    
    return st.session_state.config

