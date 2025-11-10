"""Tool to analyze historical payment and action data."""

from typing import Dict, List
from langchain_core.tools import tool

from ....models.payment import Payment, ManualAction


@tool
def analyze_historical_data_tool(payments_count: int, actions_count: int) -> Dict:
    """Analyze historical payment data to understand the dataset.
    
    Args:
        payments_count: Number of historical payments
        actions_count: Number of manual actions
        
    Returns:
        Analysis summary of the historical data
    """
    return {
        "total_payments": payments_count,
        "total_actions": actions_count,
        "coverage_rate": (actions_count / payments_count * 100) if payments_count > 0 else 0,
        "analysis": f"Dataset contains {payments_count} payments with {actions_count} manual interventions"
    }

