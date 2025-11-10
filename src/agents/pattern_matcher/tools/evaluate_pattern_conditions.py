"""Tool to evaluate pattern conditions against a payment."""

import json
from typing import Dict, List
from langchain_core.tools import tool


@tool
def evaluate_pattern_conditions_tool(
    payment_data: str,
    pattern_conditions: str,
) -> Dict:
    """Evaluate whether a payment matches pattern conditions.
    
    Args:
        payment_data: JSON string of payment data
        pattern_conditions: JSON string of pattern conditions to evaluate
        
    Returns:
        Evaluation result with matched conditions and overall match status
    """
    # Parse inputs
    payment = json.loads(payment_data) if isinstance(payment_data, str) else payment_data
    conditions = json.loads(pattern_conditions) if isinstance(pattern_conditions, str) else pattern_conditions
    
    matched_conditions = []
    all_match = True
    
    for condition in conditions:
        field = condition["field"]
        operator = condition["operator"]
        value = condition["value"]
        description = condition["description"]
        
        # Get field value from payment
        field_value = payment.get(field)
        
        if field_value is None:
            all_match = False
            continue
        
        # Evaluate based on operator
        matches = False
        if operator == "equals":
            matches = field_value == value
        elif operator == "not_equals":
            matches = field_value != value
        elif operator == "greater_than":
            matches = float(field_value) > float(value)
        elif operator == "less_than":
            matches = float(field_value) < float(value)
        elif operator == "in":
            matches = field_value in value
        elif operator == "contains":
            matches = value in str(field_value)
        
        if matches:
            matched_conditions.append(description)
        else:
            all_match = False
    
    return {
        "all_conditions_match": all_match,
        "matched_conditions": matched_conditions,
        "total_conditions": len(conditions),
        "matched_count": len(matched_conditions),
    }

