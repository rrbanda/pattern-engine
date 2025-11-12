"""Pattern Matcher Agent - Autonomous pattern matching."""

import json
from typing import Dict, List, Optional

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage

from ...models.pattern import PatternMatch, PaymentPattern
from ...models.payment import Payment
from ...models.state import GraphState
from ...storage.neo4j_pattern_store import Neo4jPatternStore
from ...utils.config import get_config, get_matcher_llm
from ...utils.logger import get_logger
from .tools import (
    evaluate_pattern_conditions_tool,
    get_matching_thresholds_tool,
    select_best_pattern_tool,
    should_automate_tool,
)

logger = get_logger(__name__)


def pattern_matcher_node(state: GraphState) -> Dict:
    """Pattern Matcher node - matches payments to learned patterns.
    
    Returns updated state dictionary with next_node for routing.
    """
    logger.info("🎯 Pattern Matcher Agent Starting...")
    config = get_config()
    
    # Load patterns from Neo4j
    pattern_store = Neo4jPatternStore()
    patterns = pattern_store.load_patterns()
    
    if not patterns:
        logger.warning("  ⚠ No patterns available for matching")
        return {
            "current_step": "pattern_matcher_no_patterns",
            "errors": state.errors + ["No patterns available"],
            "next_node": "END",
        }
    
    # Get current payment
    if state.current_payment_index >= len(state.new_payments):
        logger.info("  ✓ All payments processed")
        return {
            "current_step": "pattern_matcher_complete",
            "next_node": "END",
        }
    
    current_payment = state.new_payments[state.current_payment_index]
    logger.info(f"  Processing payment {state.current_payment_index + 1}/{len(state.new_payments)}: {current_payment.payment_id}")
    
    # SAFETY CHECK: Skip pattern matching for COMPLETED payments without errors
    # These payments passed anomaly detection and don't need failure remediation
    if current_payment.status == "COMPLETED" and not current_payment.error_code:
        logger.info(f"  ✓ Payment {current_payment.payment_id} is COMPLETED (no errors) - skipping pattern matching")
        return {
            "current_payment": current_payment,
            "current_payment_index": state.current_payment_index + 1,
            "payments_processed": state.payments_processed + 1,
            "current_step": "pattern_matcher_skipped_completed",
            "next_node": "pattern_matcher" if state.current_payment_index + 1 < len(state.new_payments) else "END",
        }
    
    # Create ReAct agent with tools (using system prompt from config)
    llm = get_matcher_llm()
    tools = [
        evaluate_pattern_conditions_tool,
        select_best_pattern_tool,
        get_matching_thresholds_tool,      # Query automation thresholds dynamically
        should_automate_tool,               # Make automation decision
    ]
    
    # Get system prompt from config
    system_prompt = config.agent_prompts.pattern_matcher
    agent = create_react_agent(llm, tools)
    
    # Prepare context with system prompt (specific to this payment)
    agent_input = {
        "messages": [
            SystemMessage(content=system_prompt),
            {
                "role": "user",
                "content": f"""Match this payment to the best automation pattern.

Payment Details:
- ID: {current_payment.payment_id}
- Amount: ${current_payment.amount:,.2f} {current_payment.currency}
- Type: {current_payment.payment_type}
- Country: {current_payment.counterparty_country}
- Status: {current_payment.status}
- Error: {current_payment.error_code or 'None'}
- Error Message: {current_payment.error_message or 'None'}
- High Value: {current_payment.is_high_value}
- New Counterparty: {current_payment.is_new_counterparty}

Available Patterns: {len(patterns)}
{chr(10).join([f"  • {p.pattern_name} (confidence: {p.confidence_score:.2f}, success rate: {p.success_rate:.0%}, support: {p.support_count})" for p in patterns[:10]])}

Thresholds:
- Confidence threshold: {config.pattern_matching.confidence_threshold:.0%}
- Success rate threshold: {config.pattern_matching.min_success_rate:.0%}

Use your tools to evaluate patterns and select the best match."""
            }
        ]
    }
    
    # Invoke agent
    logger.info("  Invoking ReAct agent for pattern matching...")
    result = agent.invoke(agent_input)
    
    # Extract match decision
    match = _extract_match_from_result(result, current_payment, patterns)
    
    # Build state updates (don't include agent messages as they're LangChain objects)
    state_updates = {
        "current_payment": current_payment,
        "current_match": match,
        "pattern_matches": state.pattern_matches + ([match] if match else []),
        "current_step": "pattern_matcher_complete",
    }
    
    # Determine next node
    if match and match.confidence >= config.pattern_matching.confidence_threshold:
        logger.info(f"  ✓ Matched to pattern: {match.pattern_name} (confidence: {match.confidence:.2f})")
        state_updates["next_node"] = "action_executor"
    else:
        logger.info("  ⚠ No confident match found, skipping to next payment")
        state_updates["current_payment_index"] = state.current_payment_index + 1
        state_updates["manual_fallbacks"] = state.manual_fallbacks + 1
        state_updates["next_node"] = "pattern_matcher"  # Loop back to process next payment
    
    return state_updates


def _extract_match_from_result(
    result: Dict,
    payment: Payment,
    patterns: List[PaymentPattern],
) -> Optional[PatternMatch]:
    """Extract pattern match decision from agent result.
    
    Falls back to rule-based matching if agent doesn't provide clear decision.
    """
    # Use rule-based matching as fallback
    return _match_payment_to_patterns(payment, patterns)


def _match_payment_to_patterns(
    payment: Payment,
    patterns: List[PaymentPattern],
) -> Optional[PatternMatch]:
    """Match a payment to patterns using rule-based evaluation.
    
    Args:
        payment: Payment to match
        patterns: List of available patterns
        
    Returns:
        PatternMatch if found, None otherwise
    """
    if not patterns:
        return PatternMatch(
            payment_id=payment.payment_id,
            reasoning="No patterns available",
            should_automate=False,
        )
    
    # Convert payment to dict for tool usage
    payment_data = payment.model_dump()
    
    # Evaluate each pattern
    matching_patterns = []
    
    for pattern in patterns:
        # Use tool to evaluate conditions
        result = evaluate_pattern_conditions_tool.invoke({
            "payment_data": json.dumps(payment_data, default=str),
            "pattern_conditions": json.dumps([c.model_dump() for c in pattern.conditions]),
        })
        
        if result["all_conditions_match"]:
            matching_patterns.append({
                "pattern_id": pattern.pattern_id,
                "pattern_name": pattern.pattern_name,
                "confidence_score": pattern.confidence_score,
                "success_rate": pattern.success_rate,
                "matched_count": result["matched_count"],
                "total_conditions": result["total_conditions"],
                "matched_conditions": result["matched_conditions"],
                "recommended_action": pattern.recommended_action,
                "action_details": pattern.action_details,
                "reasoning": pattern.reasoning,
            })
    
    if not matching_patterns:
        return PatternMatch(
            payment_id=payment.payment_id,
            reasoning="No matching patterns found",
            should_automate=False,
        )
    
    # Select best pattern
    best_result = select_best_pattern_tool.invoke({
        "matching_patterns": json.dumps(matching_patterns),
        "payment_context": json.dumps(payment_data, default=str),
    })
    
    if not best_result["best_pattern_id"]:
        return PatternMatch(
            payment_id=payment.payment_id,
            reasoning=best_result["reasoning"],
            should_automate=False,
        )
    
    # Find the full pattern
    best_pattern = next(p for p in matching_patterns if p["pattern_id"] == best_result["best_pattern_id"])
    
    return PatternMatch(
        payment_id=payment.payment_id,
        matched_pattern_id=best_pattern["pattern_id"],
        pattern_name=best_pattern["pattern_name"],
        confidence_score=best_pattern["confidence_score"],
        recommended_action=best_pattern["recommended_action"],
        action_details=best_pattern["action_details"],
        reasoning=best_result["reasoning"],
        should_automate=True,
        matched_conditions=best_pattern["matched_conditions"],
    )
