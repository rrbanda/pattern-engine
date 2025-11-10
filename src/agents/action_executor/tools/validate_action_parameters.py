"""Tool to validate action parameters before execution."""

import json
from typing import Dict
from langchain_core.tools import tool


@tool
def validate_action_parameters_tool(
    action_type: str,
    action_details: str,
    payment_context: str,
) -> Dict:
    """Validate that action parameters are appropriate for the payment context.
    
    Args:
        action_type: Type of action (REPAIR, REROUTE, RETRY, APPROVE, REJECT)
        action_details: JSON string of action-specific details
        payment_context: JSON string of payment context
        
    Returns:
        Validation result with any issues or warnings
    """
    # Parse inputs
    details = json.loads(action_details) if isinstance(action_details, str) else action_details
    context = json.loads(payment_context) if isinstance(payment_context, str) else payment_context
    
    issues = []
    warnings = []
    risk_level = "LOW"
    
    # Validate based on action type
    if action_type == "REPAIR":
        if not details.get("description"):
            issues.append("REPAIR action requires a description of what to fix")
        
        # Check if repair is appropriate for error type
        error_code = context.get("error_code")
        if error_code not in ["ERR_MISSING_INFO", "ERR_INVALID_ACCOUNT"]:
            warnings.append(f"REPAIR may not be appropriate for {error_code}")
        
        risk_level = "MEDIUM"
        
    elif action_type == "REROUTE":
        if not details.get("route") and not details.get("description"):
            issues.append("REROUTE action requires routing information")
        
        # Check if it's an international payment
        payment_type = context.get("payment_type")
        if payment_type not in ["SWIFT", "WIRE"]:
            warnings.append(f"REROUTE typically used for international payments, not {payment_type}")
        
        risk_level = "MEDIUM"
        
    elif action_type == "RETRY":
        max_retries = details.get("max_retries", 3)
        if max_retries > 5:
            warnings.append(f"High retry count ({max_retries}) may cause delays")
        
        risk_level = "LOW"
        
    elif action_type == "APPROVE":
        # High value transactions need extra validation
        if context.get("is_high_value"):
            risk_level = "HIGH"
            warnings.append("High value transaction - ensure compliance checks are complete")
        
        if context.get("is_new_counterparty"):
            risk_level = "HIGH"
            warnings.append("New counterparty - additional due diligence recommended")
        
    elif action_type == "REJECT":
        # Rejection is always safe but should have good reason
        if not details.get("description") and not details.get("reason"):
            issues.append("REJECT action should include a reason")
        
        risk_level = "LOW"
    
    is_valid = len(issues) == 0
    
    return {
        "is_valid": is_valid,
        "risk_level": risk_level,
        "issues": issues,
        "warnings": warnings,
        "recommendation": "Proceed with execution" if is_valid else "Cannot execute - fix issues first"
    }

