"""Action Executor Agent - Autonomous action execution."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage

from ...models.state import GraphState
from ...utils.config import get_config, get_executor_llm
from ...utils.logger import get_logger
from .tools import (
    assess_action_risk_tool,
    execute_payment_action_tool,
    get_execution_policy_tool,
    validate_action_parameters_tool,
)

logger = get_logger(__name__)


def action_executor_node(state: GraphState) -> Dict:
    """Action Executor node - validates and executes automated actions.
    
    Returns updated state dictionary with next_node for routing.
    """
    logger.info("⚡ Action Executor Agent Starting...")
    config = get_config()
    
    if not state.current_match:
        logger.warning("  ⚠ No match to execute")
        return {
            "current_payment_index": state.current_payment_index + 1,
            "current_step": "action_executor_no_match",
            "next_node": "pattern_matcher",
        }
    
    # Create ReAct agent with tools (using system prompt from config)
    llm = get_executor_llm()
    tools = [
        validate_action_parameters_tool,
        execute_payment_action_tool,
        get_execution_policy_tool,         # Query execution policies dynamically
        assess_action_risk_tool,           # Assess action risk level
    ]
    
    # Get system prompt from config
    system_prompt = config.agent_prompts.action_executor
    agent = create_react_agent(llm, tools)
    
    # Prepare context (specific to this execution) with system prompt
    agent_input = {
        "messages": [
            SystemMessage(content=system_prompt),
            {
                "role": "user",
                "content": f"""Execute automated action for this payment.

Payment Details:
- ID: {state.current_payment.payment_id}
- Amount: ${state.current_payment.amount:,.2f}
- Error: {state.current_payment.error_code}

Matched Pattern:
- Pattern: {state.current_match.pattern_name}
- Confidence: {state.current_match.confidence:.0%}
- Reasoning: {state.current_match.reasoning}

Recommended Action:
- Action Type: {state.current_match.recommended_action}
- Action Details: {json.dumps(state.current_match.action_details, indent=2)}

IMPORTANT: You MUST use validate_action_parameters_tool FIRST before executing.
Only execute if validation passes (is_valid=true) and risk level is acceptable."""
            }
        ]
    }
    
    # Invoke agent
    logger.info("  Invoking ReAct agent for action execution...")
    result = agent.invoke(agent_input)
    
    # Extract execution result
    execution_result = _extract_execution_result(result, state)
    
    # Update metrics
    automated_actions = state.automated_actions + (1 if execution_result.get("success") else 0)
    manual_fallbacks = state.manual_fallbacks + (0 if execution_result.get("success") else 1)
    
    # Save result
    _save_execution_result(execution_result, state)
    
    # Determine next node
    if state.current_payment_index + 1 < len(state.new_payments):
        logger.info(f"  → Moving to next payment ({state.current_payment_index + 2}/{len(state.new_payments)})")
        next_node = "pattern_matcher"
    else:
        logger.info("  ✓ All payments processed, ending workflow")
        next_node = "END"
    
    # Return state updates (don't include agent messages as they're LangChain objects)
    return {
        "execution_results": state.execution_results + [execution_result],
        "current_payment_index": state.current_payment_index + 1,
        "payments_processed": state.payments_processed + 1,
        "automated_actions": automated_actions,
        "manual_fallbacks": manual_fallbacks,
        "current_step": "action_executor_complete",
        "next_node": next_node,
    }


def _extract_execution_result(result: Dict, state: GraphState) -> Dict:
    """Extract execution result from agent's work.
    
    Fallback to direct tool execution if agent doesn't provide clear output.
    """
    # Use tools directly as fallback
    validation_result = validate_action_parameters_tool.invoke({
        "action_type": state.current_match.recommended_action,
        "action_details": json.dumps(state.current_match.action_details),
        "payment_context": json.dumps(state.current_payment.model_dump(), default=str),
    })
    
    if not validation_result["is_valid"]:
        logger.warning(f"  ⚠ Validation failed: {validation_result['issues']}")
        return {
            "success": False,
            "status": "VALIDATION_FAILED",
            "message": f"Validation failed: {', '.join(validation_result['issues'])}",
            "payment_id": state.current_payment.payment_id,
            "pattern_id": state.current_match.matched_pattern_id,
            "validation": validation_result,
        }
    
    # Execute action
    execution_result = execute_payment_action_tool.invoke({
        "payment_id": state.current_payment.payment_id,
        "action_type": state.current_match.recommended_action,
        "action_details": json.dumps(state.current_match.action_details),
    })
    
    return {
        **execution_result,
        "success": execution_result.get("status") == "SUCCESS",
        "pattern_id": state.current_match.matched_pattern_id,
        "pattern_name": state.current_match.pattern_name,
        "confidence": state.current_match.confidence,
        "timestamp": datetime.now().isoformat(),
        "validation": validation_result,
    }


def _save_execution_result(execution_result: Dict, state: GraphState):
    """Save execution result to decision log."""
    try:
        config = get_config()
        decision_log_path = Path(config.storage.decisions_output_path)
        decision_log_path.mkdir(parents=True, exist_ok=True)
        
        log_file = decision_log_path / f"{state.current_payment.payment_id}_decision.json"
        with open(log_file, "w") as f:
            json.dump({
                "payment": state.current_payment.model_dump(),
                "match": state.current_match.model_dump(),
                "execution": execution_result,
            }, f, indent=2, default=str)
        
        logger.info(f"  ✓ Saved decision log to {log_file}")
    except Exception as e:
        logger.error(f"  ✗ Failed to save decision log: {e}")
