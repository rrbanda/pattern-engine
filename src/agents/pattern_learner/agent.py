"""Pattern Learner Agent - Autonomous pattern discovery."""

import json
from datetime import datetime
from typing import Dict, List

from langgraph.prebuilt import create_react_agent

from ...models.pattern import PatternCondition, PaymentPattern
from ...models.state import GraphState
from ...storage.pattern_store import PatternStore
from ...utils.config import get_config, get_learner_llm
from ...utils.logger import get_logger
from .tools import (
    analyze_historical_data_tool,
    generate_pattern_definition_tool,
    get_learning_criteria_tool,
    group_error_patterns_tool,
    validate_pattern_quality_tool,
)

logger = get_logger(__name__)


def pattern_learner_node(state: GraphState) -> Dict:
    """Pattern Learner node - discovers patterns from historical data.
    
    Returns updated state dictionary with next_node for routing.
    """
    logger.info("🔍 Pattern Learner Agent Starting...")
    config = get_config()
    
    # Check if we have data
    if not state.historical_payments or not state.manual_actions:
        logger.warning("  ⚠ No historical data available")
        next_node = "END" if state.mode == "learn" else "pattern_matcher"
        return {
            "current_step": "pattern_learner_no_data",
            "errors": state.errors + ["No historical data available"],
            "next_node": next_node,
        }
    
    logger.info(f"  Analyzing {len(state.historical_payments)} payments and {len(state.manual_actions)} actions")
    
    # Create ReAct agent with tools (using system prompt from config)
    llm = get_learner_llm()
    tools = [
        analyze_historical_data_tool,
        group_error_patterns_tool,
        generate_pattern_definition_tool,
        get_learning_criteria_tool,        # Query quality criteria dynamically
        validate_pattern_quality_tool,      # Validate pattern quality
    ]
    
    # Get system prompt from config and use it as prompt
    system_prompt = config.agent_prompts.pattern_learner
    agent = create_react_agent(
        llm, 
        tools, 
        prompt=system_prompt  # System prompt for the agent
    )
    
    # Prepare context for agent (specific to this invocation)
    agent_input = {
        "messages": [
            {
                "role": "user",
                "content": f"""Analyze historical payment data to discover automation patterns.

Dataset Overview:
- Historical Payments: {len(state.historical_payments)}
- Manual Actions: {len(state.manual_actions)}
- Coverage: {len(state.manual_actions)/len(state.historical_payments)*100:.1f}% of payments have manual actions

Requirements:
- Minimum support: {config.pattern_learning.min_support} cases
- Minimum success rate: {config.pattern_learning.min_success_rate:.0%}

Use your tools systematically to discover high-confidence automation patterns."""
            }
        ]
    }
    
    # Invoke ReAct agent
    logger.info("  Invoking ReAct agent with pattern discovery tools...")
    result = agent.invoke(agent_input)
    
    # Extract patterns from agent's tool calls and reasoning
    patterns = _extract_patterns_from_result(result, state)
    
    # Save patterns
    if patterns:
        pattern_store = PatternStore()
        pattern_store.save_patterns(patterns)
        logger.info(f"  ✓ Learned and saved {len(patterns)} patterns")
    
    # Determine next node
    if state.mode == "learn":
        # Learning mode ends after pattern discovery
        next_node = "END"
        logger.info("  → Learning complete, ending workflow")
    else:
        # Processing mode continues to pattern matching
        next_node = "pattern_matcher"
        logger.info("  → Proceeding to pattern matcher")
    
    # Return state updates (don't include agent messages as they're LangChain objects)
    return {
        "learned_patterns": patterns,
        "patterns_discovered": len(patterns),
        "current_step": "pattern_learner_complete",
        "next_node": next_node,
    }


def _extract_patterns_from_result(result: Dict, state: GraphState) -> List[PaymentPattern]:
    """Extract patterns from agent result.
    
    Fallback to rule-based pattern extraction if agent doesn't provide clear output.
    """
    patterns = []
    config = get_config()
    learning_config = config.pattern_learning
    
    # Build action lookup
    action_by_payment = {action.payment_id: action for action in state.manual_actions}
    
    # Group payments by error patterns
    error_groups: Dict[str, List] = {}
    for payment in state.historical_payments:
        if payment.error_code and payment.payment_id in action_by_payment:
            action = action_by_payment[payment.payment_id]
            key = f"{payment.error_code}_{action.action_type}"
            if key not in error_groups:
                error_groups[key] = []
            error_groups[key].append({
                "payment": payment,
                "action": action,
            })
    
    pattern_id = 1
    for group_key, group_items in error_groups.items():
        if len(group_items) < learning_config.min_support:
            continue
        
        # Calculate success rate
        successful = sum(1 for item in group_items if item["action"].outcome == "SUCCESS")
        success_rate = successful / len(group_items)
        
        if success_rate < learning_config.min_success_rate:
            continue
        
        # Get first example to extract error code and action
        first_item = group_items[0]
        error_code = first_item["payment"].error_code
        action_type = first_item["action"].action_type
        
        # Use tool to generate pattern definition
        examples = [
            {
                "payment_id": item["payment"].payment_id,
                "error_message": item["payment"].error_message,
                "action_details": item["action"].action_details,
            }
            for item in group_items[:5]
        ]
        
        pattern_def = generate_pattern_definition_tool.invoke({
            "error_code": error_code,
            "action_type": action_type,
            "examples": json.dumps(examples),
            "support_count": len(group_items),
            "success_rate": success_rate,
        })
        
        # Create pattern object
        pattern = PaymentPattern(
            pattern_id=f"PAT-{pattern_id:03d}",
            pattern_name=pattern_def["name"],
            description=pattern_def["description"],
            conditions=[
                PatternCondition(**cond) for cond in pattern_def["conditions"]
            ],
            recommended_action=pattern_def["recommended_action"],
            action_details=pattern_def["action_details"],
            confidence_score=min(success_rate + learning_config.confidence_boost, 1.0),
            support_count=pattern_def["support_count"],
            success_rate=pattern_def["success_rate"],
            example_payment_ids=[item["payment"].payment_id for item in group_items[:5]],
            reasoning=pattern_def["reasoning"],
            created_at=datetime.now(),
        )
        
        patterns.append(pattern)
        pattern_id += 1
        
        logger.info(f"  ✓ Learned pattern: {pattern.pattern_name} (support={len(group_items)}, confidence={pattern.confidence_score:.2f})")
    
    return patterns
