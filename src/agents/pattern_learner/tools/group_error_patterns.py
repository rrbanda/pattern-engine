"""Tool to group payments by error patterns."""

from typing import Dict, List
from langchain_core.tools import tool


@tool
def group_error_patterns_tool(
    payments_data: str,
    actions_data: str,
) -> Dict:
    """Group payments by error code and action type to identify patterns.
    
    This tool analyzes payment errors and their corresponding manual actions
    to find recurring patterns that can be automated.
    
    Args:
        payments_data: JSON string of payment data
        actions_data: JSON string of action data
        
    Returns:
        Dictionary of error pattern groups with statistics
    """
    import json
    
    # Parse input data with robust error handling
    try:
        payments = json.loads(payments_data) if isinstance(payments_data, str) else payments_data
    except (json.JSONDecodeError, ValueError, TypeError):
        payments = []
    
    try:
        actions = json.loads(actions_data) if isinstance(actions_data, str) else actions_data
    except (json.JSONDecodeError, ValueError, TypeError):
        actions = []
    
    # Ensure we have lists
    if not isinstance(payments, list):
        payments = [payments] if payments else []
    if not isinstance(actions, list):
        actions = [actions] if actions else []
    
    # Build action lookup with safety check
    action_by_payment = {}
    for action in actions:
        if isinstance(action, dict) and "payment_id" in action:
            action_by_payment[action["payment_id"]] = action
    
    # Group by error patterns
    error_groups = {}
    for payment in payments:
        if not isinstance(payment, dict):
            continue
        if payment.get("error_code") and payment.get("payment_id") in action_by_payment:
            action = action_by_payment[payment["payment_id"]]
            if not isinstance(action, dict) or "action_type" not in action:
                continue
            key = f"{payment['error_code']}_{action['action_type']}"
            
            if key not in error_groups:
                error_groups[key] = {
                    "error_code": payment["error_code"],
                    "action_type": action["action_type"],
                    "count": 0,
                    "success_count": 0,
                    "examples": []
                }
            
            error_groups[key]["count"] += 1
            if action["outcome"] == "SUCCESS":
                error_groups[key]["success_count"] += 1
            
            if len(error_groups[key]["examples"]) < 5:
                error_groups[key]["examples"].append({
                    "payment_id": payment["payment_id"],
                    "error_message": payment.get("error_message"),
                    "action_details": action["action_details"],
                })
    
    # Calculate success rates
    for group in error_groups.values():
        group["success_rate"] = group["success_count"] / group["count"] if group["count"] > 0 else 0
    
    return {
        "total_groups": len(error_groups),
        "groups": error_groups
    }

