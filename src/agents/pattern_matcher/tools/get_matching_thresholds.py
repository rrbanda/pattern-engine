"""Tool to query pattern matching thresholds dynamically."""

from langchain_core.tools import tool


@tool
def get_matching_thresholds_tool() -> dict:
    """Get the current thresholds for pattern matching and automation decisions.
    
    Returns the confidence and success rate thresholds that determine when
    a payment should be automated. Use this to make informed automation decisions.
    
    Returns:
        Dictionary with confidence_threshold, min_success_rate, and reasoning
    """
    from ....utils.config import get_config
    
    config = get_config()
    
    return {
        "confidence_threshold": config.pattern_matching.confidence_threshold,
        "min_success_rate": config.pattern_matching.min_success_rate,
        "description": "Thresholds for automation decisions",
        "reasoning": (
            f"Automate only when pattern confidence >= {config.pattern_matching.confidence_threshold:.0%} "
            f"AND success rate >= {config.pattern_matching.min_success_rate:.0%}. "
            f"This conservative approach ensures safety and reliability."
        ),
        "policy": "When in doubt, route to manual review"
    }


@tool
def should_automate_tool(confidence: float, success_rate: float, is_high_value: bool = False) -> dict:
    """Determine if a payment should be automated based on thresholds.
    
    Use this to make the final automation decision after matching a pattern.
    Considers confidence, success rate, and payment risk factors.
    
    Args:
        confidence: Pattern confidence score (0.0 to 1.0)
        success_rate: Historical success rate (0.0 to 1.0)
        is_high_value: Whether this is a high-value payment (requires extra caution)
    
    Returns:
        Dictionary with should_automate decision, reasoning, and risk assessment
    """
    from ....utils.config import get_config
    
    config = get_config()
    
    meets_confidence = confidence >= config.pattern_matching.confidence_threshold
    meets_success = success_rate >= config.pattern_matching.min_success_rate
    
    # High-value payments require even higher confidence
    high_value_penalty = 0.05 if is_high_value else 0.0
    adjusted_threshold = config.pattern_matching.confidence_threshold + high_value_penalty
    
    should_automate = (
        meets_confidence and 
        meets_success and 
        (confidence >= adjusted_threshold if is_high_value else True)
    )
    
    risk_level = "HIGH" if is_high_value else "MEDIUM" if confidence < 0.9 else "LOW"
    
    return {
        "should_automate": should_automate,
        "confidence": confidence,
        "success_rate": success_rate,
        "is_high_value": is_high_value,
        "confidence_threshold": adjusted_threshold,
        "success_threshold": config.pattern_matching.min_success_rate,
        "meets_confidence_threshold": confidence >= adjusted_threshold,
        "meets_success_threshold": meets_success,
        "risk_level": risk_level,
        "reasoning": (
            f"{'AUTOMATE' if should_automate else 'MANUAL REVIEW'}: "
            f"Confidence {confidence:.0%} ({'✓' if confidence >= adjusted_threshold else '✗'} >= {adjusted_threshold:.0%}), "
            f"Success rate {success_rate:.0%} ({'✓' if meets_success else '✗'} >= {config.pattern_matching.min_success_rate:.0%}). "
            f"Risk: {risk_level}."
        ),
        "recommendation": (
            "Safe to automate" if should_automate else 
            "Route to manual review for safety"
        )
    }

