"""Tool to query pattern learning criteria dynamically."""

from langchain_core.tools import tool


@tool
def get_learning_criteria_tool() -> dict:
    """Get the current criteria for pattern learning.
    
    Returns the quality thresholds that patterns must meet to be considered
    viable for automation. Use this to understand what makes a good pattern.
    
    Returns:
        Dictionary with min_support, min_success_rate, and reasoning
    """
    from ....utils.config import get_config
    
    config = get_config()
    
    return {
        "min_support": config.pattern_learning.min_support,
        "min_success_rate": config.pattern_learning.min_success_rate,
        "confidence_boost": config.pattern_learning.confidence_boost,
        "description": "Quality criteria for pattern viability",
        "reasoning": (
            f"Patterns need at least {config.pattern_learning.min_support} supporting cases "
            f"and a {config.pattern_learning.min_success_rate:.0%} success rate to ensure "
            f"reliability and sufficient evidence for automation."
        )
    }


@tool
def validate_pattern_quality_tool(support_count: int, success_rate: float) -> dict:
    """Validate if a pattern meets quality criteria.
    
    Use this to check if a discovered pattern is viable for automation
    based on its support count and success rate.
    
    Args:
        support_count: Number of historical cases supporting this pattern
        success_rate: Success rate of the action (0.0 to 1.0)
    
    Returns:
        Dictionary with is_valid flag, detailed checks, and reasoning
    """
    from ....utils.config import get_config
    
    config = get_config()
    
    meets_support = support_count >= config.pattern_learning.min_support
    meets_success = success_rate >= config.pattern_learning.min_success_rate
    is_valid = meets_support and meets_success
    
    return {
        "is_valid": is_valid,
        "support_count": support_count,
        "success_rate": success_rate,
        "min_support_required": config.pattern_learning.min_support,
        "min_success_rate_required": config.pattern_learning.min_success_rate,
        "meets_support_threshold": meets_support,
        "meets_success_threshold": meets_success,
        "reasoning": (
            f"Pattern {'PASSES' if is_valid else 'FAILS'} quality checks. "
            f"Support: {support_count} ({'✓' if meets_support else '✗'} >= {config.pattern_learning.min_support}). "
            f"Success rate: {success_rate:.0%} ({'✓' if meets_success else '✗'} >= {config.pattern_learning.min_success_rate:.0%})."
        ),
        "recommendation": "Viable for automation" if is_valid else "Needs more evidence or higher success rate"
    }

