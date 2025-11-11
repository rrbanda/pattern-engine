"""LangGraph state definition."""

from typing import Annotated, Any, Dict, List, Optional

from langgraph.graph import add_messages
from pydantic import BaseModel, Field

from .payment import ManualAction, Payment
from .pattern import PatternMatch, PaymentPattern


class GraphState(BaseModel):
    """State object passed between LangGraph nodes."""

    # Workflow control
    mode: str = "process"  # "learn" or "process"
    current_step: str = ""
    next_node: str = ""  # For routing decisions
    
    # Data for learning mode
    historical_payments: List[Payment] = Field(default_factory=list)
    manual_actions: List[ManualAction] = Field(default_factory=list)
    learned_patterns: List[PaymentPattern] = Field(default_factory=list)
    
    # Data for processing mode
    new_payments: List[Payment] = Field(default_factory=list)
    current_payment: Optional[Payment] = None
    current_payment_index: int = 0
    
    # Anomaly detection results (NEW)
    high_risk_payments: List[Payment] = Field(default_factory=list)
    anomaly_detection_results: List[Dict[str, Any]] = Field(default_factory=list)
    anomaly_detection_enabled: bool = True  # Toggle anomaly detection on/off
    
    # Pattern matching results
    pattern_matches: List[PatternMatch] = Field(default_factory=list)
    current_match: Optional[PatternMatch] = None
    
    # Execution results
    execution_results: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Agent messages/reasoning
    messages: Annotated[List[Dict[str, str]], add_messages] = Field(default_factory=list)
    
    # Metrics and tracking
    patterns_discovered: int = 0
    payments_processed: int = 0
    automated_actions: int = 0
    manual_fallbacks: int = 0
    anomalies_detected: int = 0  # NEW
    high_risk_flagged: int = 0  # NEW
    errors: List[str] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True

