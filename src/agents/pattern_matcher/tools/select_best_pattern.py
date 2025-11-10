"""Tool to select the best pattern from multiple matches."""

import json
from typing import Dict, List
from langchain_core.tools import tool


@tool
def select_best_pattern_tool(
    matching_patterns: str,
    payment_context: str,
) -> Dict:
    """Select the best matching pattern when multiple patterns match.
    
    Uses confidence score, success rate, and specificity to determine
    the most appropriate pattern for automation.
    
    Args:
        matching_patterns: JSON string of matching patterns with their scores
        payment_context: JSON string of payment context for decision making
        
    Returns:
        Best pattern selection with reasoning
    """
    # Parse inputs
    patterns = json.loads(matching_patterns) if isinstance(matching_patterns, str) else matching_patterns
    context = json.loads(payment_context) if isinstance(payment_context, str) else payment_context
    
    if not patterns:
        return {
            "best_pattern_id": None,
            "reasoning": "No matching patterns found",
            "should_automate": False,
        }
    
    if len(patterns) == 1:
        pattern = patterns[0]
        confidence = pattern.get("confidence_score", pattern.get("confidence", 0.75))
        success_rate = pattern.get("success_rate", 0.8)
        return {
            "best_pattern_id": pattern.get("pattern_id", "UNKNOWN"),
            "pattern_name": pattern.get("pattern_name", "Unknown Pattern"),
            "reasoning": f"Single pattern match with {confidence:.1%} confidence",
            "confidence": confidence,
            "should_automate": confidence >= 0.7 and success_rate >= 0.8,
        }
    
    # Score each pattern
    scored_patterns = []
    for pattern in patterns:
        # Calculate composite score
        # Higher confidence and success rate = better
        # More conditions matched = more specific = better
        confidence = pattern.get("confidence_score", pattern.get("confidence", 0.75))
        success_rate = pattern.get("success_rate", 0.8)
        score = (
            confidence * 0.4 +
            success_rate * 0.4 +
            (pattern.get("matched_count", 0) / max(pattern.get("total_conditions", 1), 1)) * 0.2
        )
        
        scored_patterns.append({
            **pattern,
            "composite_score": score,
            "confidence_score": confidence,  # Normalize field name
            "success_rate": success_rate
        })
    
    # Sort by composite score
    scored_patterns.sort(key=lambda x: x["composite_score"], reverse=True)
    best = scored_patterns[0]
    
    best_confidence = best.get("confidence_score", 0.75)
    best_success_rate = best.get("success_rate", 0.8)
    
    return {
        "best_pattern_id": best.get("pattern_id", "UNKNOWN"),
        "pattern_name": best.get("pattern_name", "Unknown Pattern"),
        "reasoning": f"Selected based on composite score {best['composite_score']:.2f} "
                    f"(confidence: {best_confidence:.1%}, success rate: {best_success_rate:.1%})",
        "confidence": best_confidence,
        "success_rate": best_success_rate,
        "should_automate": best_confidence >= 0.7 and best_success_rate >= 0.8,
        "composite_score": best["composite_score"],
    }

