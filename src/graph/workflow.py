"""LangGraph workflow - pure agentic with conditional routing."""

from typing import Literal

from langgraph.graph import END, START, StateGraph

from ..agents.action_executor import action_executor_node
from ..agents.anomaly_detector import anomaly_detector_node  # NEW
from ..agents.pattern_learner import pattern_learner_node
from ..agents.pattern_matcher import pattern_matcher_node
from ..models.state import GraphState


def route_after_start(state: GraphState) -> Literal["anomaly_detector", "pattern_learner"]:
    """Route after START based on mode and anomaly detection setting."""
    # If processing mode AND anomaly detection enabled, go to anomaly detector
    if state.mode == "process" and state.anomaly_detection_enabled:
        return "anomaly_detector"
    # Otherwise go to pattern learner (learning mode or processing without anomaly detection)
    return "pattern_learner"


def route_after_anomaly_detector(state: GraphState) -> Literal["pattern_matcher", "__end__"]:
    """Route after anomaly detector based on safe payments.
    
    Logic:
    - High-risk payments → Already filtered out to manual review (not in new_payments)
    - Safe payments with errors → Pattern matcher (failure remediation)
    - Safe payments without errors → END (normal processing complete)
    
    Note: If mixed batch (some COMPLETED, some FAILED), all go to pattern_matcher.
    The pattern_matcher itself will skip COMPLETED payments and process FAILED ones.
    """
    if not state.new_payments:
        # All payments flagged as high-risk
        return END
    
    # Check if any safe payments have errors (need failure remediation)
    has_errors = any(p.error_code for p in state.new_payments)
    
    if has_errors:
        # At least one failed payment needs pattern matching for auto-remediation
        # Pattern matcher will intelligently skip COMPLETED payments
        return "pattern_matcher"
    else:
        # All safe COMPLETED payments - anomaly detection complete
        return END


def route_after_learner(state: GraphState) -> Literal["pattern_matcher", "__end__"]:
    """Route after pattern learner based on mode."""
    next_node = state.next_node if state.next_node else END
    # Convert END constant to string
    if next_node == "END":
        return END
    return next_node


def route_after_matcher(state: GraphState) -> Literal["action_executor", "pattern_matcher", "__end__"]:
    """Route after pattern matcher based on match decision."""
    next_node = state.next_node if state.next_node else END
    # Convert END constant to string
    if next_node == "END":
        return END
    return next_node


def route_after_executor(state: GraphState) -> Literal["pattern_matcher", "__end__"]:
    """Route after action executor to next payment or end."""
    next_node = state.next_node if state.next_node else END
    # Convert END constant to string
    if next_node == "END":
        return END
    return next_node


def create_workflow() -> StateGraph:
    """Create dual-purpose LangGraph workflow: Anomaly Detection + Failure Remediation.
    
    PRIMARY USE CASE: Anomaly Detection (Proactive)
    -----------------------------------------------
    Analyzes ALL incoming payments for suspicious patterns before processing.
    Detects fraud, compliance risks, and operational errors using statistical baselines.
    
    EXTENSION: Failure Remediation (Reactive)
    -----------------------------------------
    When payments fail despite passing anomaly checks, learns from historical
    patterns to auto-fix known issues and reduce manual intervention.
    
    Flow:
    1. START → route based on mode:
       - Process mode: anomaly_detector → analyze ALL payments
       - Learn mode: pattern_learner → discover remediation patterns
    
    2. After anomaly_detector:
       - High-risk payments → Manual review (END)
       - Safe payments with errors → pattern_matcher (failure remediation)
       - Safe payments without errors → END (normal processing)
    
    3. Pattern matcher → action_executor (if pattern found for failed payment)
    
    4. Action executor → pattern_matcher (next payment) or END
    
    Each node is an autonomous agent that uses ReAct pattern.
    """
    workflow = StateGraph(GraphState)
    
    # Add agent nodes
    workflow.add_node("anomaly_detector", anomaly_detector_node)  # NEW
    workflow.add_node("pattern_learner", pattern_learner_node)
    workflow.add_node("pattern_matcher", pattern_matcher_node)
    workflow.add_node("action_executor", action_executor_node)
    
    # Set entry point with conditional routing
    workflow.add_conditional_edges(START, route_after_start)
    
    # Add conditional routing
    workflow.add_conditional_edges("anomaly_detector", route_after_anomaly_detector)  # NEW
    workflow.add_conditional_edges("pattern_learner", route_after_learner)
    workflow.add_conditional_edges("pattern_matcher", route_after_matcher)
    workflow.add_conditional_edges("action_executor", route_after_executor)
    
    # Compile without checkpointer - LangGraph dev handles persistence automatically
    return workflow.compile()


# Create the compiled graph instance for LangGraph dev
app = create_workflow()
