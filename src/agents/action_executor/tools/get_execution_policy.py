"""Tool to query execution policies dynamically."""

from langchain_core.tools import tool


@tool
def get_execution_policy_tool() -> dict:
    """Get the current execution policy and safety guidelines.
    
    Returns the policies that govern how actions should be validated and executed.
    Use this to understand safety requirements and risk management.
    
    Returns:
        Dictionary with execution policies, risk levels, and safety guidelines
    """
    return {
        "validation_required": True,
        "validation_policy": "ALWAYS validate before executing - no exceptions",
        "risk_levels": {
            "LOW": "Routine actions with high success rates - safe to automate",
            "MEDIUM": "Proceed with caution - review validation details",
            "HIGH": "Manual review recommended - note all warnings"
        },
        "execution_principles": [
            "Validation is mandatory, not optional",
            "If validation fails, DO NOT execute",
            "If parameters are missing, DO NOT execute",
            "High-risk actions require extra scrutiny",
            "When unsure, err on the side of caution",
            "Every execution must be traceable"
        ],
        "failure_handling": {
            "validation_failure": "Log the issue and route to manual review",
            "missing_parameters": "Request additional information",
            "high_risk": "Escalate to senior processor or manual review"
        },
        "reasoning": (
            "Safety-first approach ensures that automation doesn't introduce risk. "
            "Failed validations aren't failures - they're the safety system working correctly."
        )
    }


@tool
def assess_action_risk_tool(action_type: str, amount: float, is_high_value: bool = False) -> dict:
    """Assess the risk level of an action before execution.
    
    Use this to understand the risk profile of an action and determine
    the appropriate level of caution needed.
    
    Args:
        action_type: Type of action (REPAIR, REROUTE, RETRY, APPROVE, REJECT)
        amount: Payment amount
        is_high_value: Whether this is a high-value payment
    
    Returns:
        Dictionary with risk_level, risk_factors, and recommendations
    """
    # Risk scoring based on action type
    action_risk_scores = {
        "RETRY": 1,      # Low risk - just retrying
        "REPAIR": 2,     # Low-medium - fixing data
        "REROUTE": 2,    # Low-medium - changing route
        "REJECT": 1,     # Low - stopping payment
        "APPROVE": 3,    # Medium-high - allowing to proceed
    }
    
    base_risk = action_risk_scores.get(action_type, 2)
    
    # Adjust for high-value payments
    if is_high_value:
        base_risk += 1
    
    # Determine risk level
    if base_risk <= 1:
        risk_level = "LOW"
        recommendation = "Safe to automate with standard validation"
    elif base_risk <= 2:
        risk_level = "MEDIUM"
        recommendation = "Automate with careful validation and logging"
    else:
        risk_level = "HIGH"
        recommendation = "Consider manual review, especially for high-value payments"
    
    risk_factors = []
    if action_type == "APPROVE":
        risk_factors.append("Approval actions carry higher risk")
    if is_high_value:
        risk_factors.append(f"High-value payment (${amount:,.2f})")
    if amount > 100000:
        risk_factors.append("Amount exceeds $100k threshold")
    
    return {
        "risk_level": risk_level,
        "risk_score": base_risk,
        "action_type": action_type,
        "amount": amount,
        "is_high_value": is_high_value,
        "risk_factors": risk_factors if risk_factors else ["Standard risk profile"],
        "recommendation": recommendation,
        "reasoning": (
            f"Action '{action_type}' has {risk_level} risk. "
            f"Base risk: {action_risk_scores.get(action_type, 2)}/3. "
            f"{'Elevated due to high value. ' if is_high_value else ''}"
        )
    }

