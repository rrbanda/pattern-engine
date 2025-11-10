"""Tool to generate pattern definitions from grouped data."""

import json
from typing import Dict, List
from langchain_core.tools import tool


@tool
def generate_pattern_definition_tool(
    error_code: str,
    action_type: str,
    examples: str,
    support_count: int,
    success_rate: float,
) -> Dict:
    """Generate a pattern definition from error examples.
    
    Creates a structured pattern with conditions, actions, and reasoning
    based on historical examples of similar payment errors.
    
    Args:
        error_code: The error code this pattern addresses
        action_type: The type of action to take (REPAIR, REROUTE, etc.)
        examples: JSON string of example cases
        support_count: Number of historical cases supporting this pattern
        success_rate: Historical success rate (0.0-1.0)
        
    Returns:
        Pattern definition with conditions and action details
    """
    # Parse examples - handle both string and already-parsed inputs
    try:
        example_list = json.loads(examples) if isinstance(examples, str) else examples
    except (json.JSONDecodeError, ValueError):
        example_list = []
    
    # Ensure we have a list
    if not isinstance(example_list, list):
        example_list = [example_list] if example_list else []
    
    # Generate pattern based on error code and action type
    pattern_templates = {
        "ERR_MISSING_INFO": {
            "name": f"Repair Missing Information - {action_type}",
            "description": "Automatically repair payments with missing beneficiary or routing information",
            "conditions": [
                {
                    "field": "error_code",
                    "operator": "equals",
                    "value": error_code,
                    "description": f"Error code is {error_code}"
                },
                {
                    "field": "payment_type",
                    "operator": "in",
                    "value": ["SWIFT", "WIRE"],
                    "description": "International or wire transfer"
                }
            ],
            "action_details": {
                "description": "Add missing beneficiary bank details",
                "fields_to_update": ["beneficiary_bank_swift", "intermediary_bank"]
            }
        },
        "ERR_INVALID_ACCOUNT": {
            "name": f"Repair Invalid Account - {action_type}",
            "description": "Fix account number validation errors",
            "conditions": [
                {
                    "field": "error_code",
                    "operator": "equals",
                    "value": error_code,
                    "description": f"Error code is {error_code}"
                }
            ],
            "action_details": {
                "description": "Correct destination account number",
                "validation": "check_digit_verification"
            }
        },
        "ERR_TIMEOUT": {
            "name": f"Retry After Timeout - {action_type}",
            "description": "Automatically retry payments after gateway timeout",
            "conditions": [
                {
                    "field": "error_code",
                    "operator": "equals",
                    "value": error_code,
                    "description": f"Error code is {error_code}"
                }
            ],
            "action_details": {
                "description": "Retry payment after gateway recovery",
                "retry_delay_seconds": 300,
                "max_retries": 3
            }
        },
        "ERR_ROUTING": {
            "name": f"Reroute Payment - {action_type}",
            "description": "Route payment through alternative correspondent bank",
            "conditions": [
                {
                    "field": "error_code",
                    "operator": "equals",
                    "value": error_code,
                    "description": f"Error code is {error_code}"
                },
                {
                    "field": "payment_type",
                    "operator": "equals",
                    "value": "SWIFT",
                    "description": "SWIFT payment type"
                }
            ],
            "action_details": {
                "description": "Route via correspondent bank",
                "route": "correspondent_bank_network"
            }
        },
        "ERR_COMPLIANCE": {
            "name": f"Approve After Compliance Review - {action_type}",
            "description": "Automatically approve after compliance checks pass",
            "conditions": [
                {
                    "field": "error_code",
                    "operator": "equals",
                    "value": error_code,
                    "description": f"Error code is {error_code}"
                },
                {
                    "field": "is_high_value",
                    "operator": "equals",
                    "value": True,
                    "description": "High value transaction"
                }
            ],
            "action_details": {
                "description": "Approve after compliance verification",
                "compliance_checks": ["sanctions_screening", "aml_review"]
            }
        },
    }
    
    # Get template or create generic one
    template = pattern_templates.get(error_code, {
        "name": f"{error_code} - {action_type}",
        "description": f"Handle {error_code} errors with {action_type} action",
        "conditions": [
            {
                "field": "error_code",
                "operator": "equals",
                "value": error_code,
                "description": f"Error code is {error_code}"
            }
        ],
        "action_details": {
            "description": f"Execute {action_type} action",
            "error_code": error_code
        }
    })
    
    # Add metadata
    template["recommended_action"] = action_type
    template["support_count"] = support_count
    template["success_rate"] = success_rate
    template["reasoning"] = f"Pattern identified from {support_count} historical cases with {success_rate:.1%} success rate. " \
                           f"Consistently resolves {error_code} errors through {action_type} action."
    
    return template

