"""LangGraph workflow - pure agentic with conditional routing."""

from typing import Literal

from langgraph.graph import END, START, StateGraph

from ..agents.action_executor import action_executor_node
from ..agents.pattern_learner import pattern_learner_node
from ..agents.pattern_matcher import pattern_matcher_node
from ..models.state import GraphState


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
    """Create pure agentic LangGraph workflow.
    
    Each node is an autonomous agent that uses ReAct pattern.
    Routing is controlled by conditional edges reading state.next_node.
    """
    workflow = StateGraph(GraphState)
    
    # Add agent nodes
    workflow.add_node("pattern_learner", pattern_learner_node)
    workflow.add_node("pattern_matcher", pattern_matcher_node)
    workflow.add_node("action_executor", action_executor_node)
    
    # Set entry point
    workflow.add_edge(START, "pattern_learner")
    
    # Add conditional routing
    workflow.add_conditional_edges("pattern_learner", route_after_learner)
    workflow.add_conditional_edges("pattern_matcher", route_after_matcher)
    workflow.add_conditional_edges("action_executor", route_after_executor)
    
    return workflow.compile()


# Create the compiled graph instance for LangGraph dev
# LangGraph dev handles persistence automatically
app = create_workflow()
