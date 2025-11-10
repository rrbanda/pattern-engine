"""Tool to execute payment actions via simulator."""

import json
from typing import Dict
from langchain_core.tools import tool


# Global simulator instance
_simulator = None


def get_simulator():
    """Get or create simulator instance."""
    global _simulator
    if _simulator is None:
        from ....simulator.payment_system import PaymentSystemSimulator
        from ....utils.config import get_config
        config = get_config()
        _simulator = PaymentSystemSimulator(success_rate=config.simulator.success_rate)
    return _simulator


@tool
def execute_payment_action_tool(
    payment_id: str,
    action_type: str,
    action_details: str,
) -> Dict:
    """Execute an automated action on a payment.
    
    This tool interacts with the payment system to execute the specified action.
    All actions are currently simulated for demo purposes.
    
    Args:
        payment_id: ID of the payment to act on
        action_type: Type of action (REPAIR, REROUTE, RETRY, APPROVE, REJECT)
        action_details: JSON string of action-specific parameters
        
    Returns:
        Execution result with status and details
    """
    # Parse action details
    details = json.loads(action_details) if isinstance(action_details, str) else action_details
    
    # Get simulator
    simulator = get_simulator()
    
    # Create a minimal payment object for simulation
    # In production, this would fetch the actual payment from the system
    from ....models.payment import Payment
    from datetime import datetime
    
    # Create a dummy payment object (in production, fetch from DB)
    payment = Payment(
        payment_id=payment_id,
        amount=10000.0,
        currency="USD",
        source_account="ACC-0000",
        destination_account="ACC-9999",
        counterparty_name="Counterparty",
        counterparty_country="US",
        payment_type="SWIFT",
        status="FAILED",
        timestamp=datetime.now(),
        business_day="Monday",
        hour_of_day=14,
    )
    
    # Execute via simulator
    result = simulator.execute_action(
        payment=payment,
        action_type=action_type,
        action_details=details,
    )
    
    return {
        "payment_id": payment_id,
        "action_type": action_type,
        "status": result["status"],
        "message": result["message"],
        "simulated": result["simulated"],
        "details": details,
    }

