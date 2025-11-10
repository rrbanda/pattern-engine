"""Simulated payment system for action execution."""

import random
from typing import Dict, Any, Literal

from ..models.payment import Payment


class PaymentSystemSimulator:
    """Simulates payment system actions."""

    def __init__(self, success_rate: float = 0.95):
        """Initialize simulator.
        
        Args:
            success_rate: Probability of successful action execution (0.0-1.0)
        """
        self.success_rate = success_rate
        self.execution_log = []

    def execute_repair(self, payment: Payment, action_details: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate repair action on a payment.
        
        Args:
            payment: Payment to repair
            action_details: Details of the repair action
            
        Returns:
            Execution result
        """
        success = random.random() < self.success_rate
        
        result = {
            "action": "REPAIR",
            "payment_id": payment.payment_id,
            "action_details": action_details,
            "status": "SUCCESS" if success else "FAILED",
            "message": self._get_repair_message(success, action_details),
            "simulated": True,
        }
        
        self.execution_log.append(result)
        return result

    def execute_reroute(self, payment: Payment, action_details: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate reroute action on a payment.
        
        Args:
            payment: Payment to reroute
            action_details: Details of the reroute action
            
        Returns:
            Execution result
        """
        success = random.random() < self.success_rate
        
        result = {
            "action": "REROUTE",
            "payment_id": payment.payment_id,
            "action_details": action_details,
            "status": "SUCCESS" if success else "FAILED",
            "message": self._get_reroute_message(success, action_details),
            "simulated": True,
        }
        
        self.execution_log.append(result)
        return result

    def execute_retry(self, payment: Payment, action_details: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate retry action on a payment.
        
        Args:
            payment: Payment to retry
            action_details: Details of the retry action
            
        Returns:
            Execution result
        """
        success = random.random() < self.success_rate
        
        result = {
            "action": "RETRY",
            "payment_id": payment.payment_id,
            "action_details": action_details,
            "status": "SUCCESS" if success else "FAILED",
            "message": self._get_retry_message(success),
            "simulated": True,
        }
        
        self.execution_log.append(result)
        return result

    def execute_approve(self, payment: Payment, action_details: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate approve action on a payment.
        
        Args:
            payment: Payment to approve
            action_details: Details of the approval
            
        Returns:
            Execution result
        """
        success = random.random() < self.success_rate
        
        result = {
            "action": "APPROVE",
            "payment_id": payment.payment_id,
            "action_details": action_details,
            "status": "SUCCESS" if success else "FAILED",
            "message": self._get_approve_message(success),
            "simulated": True,
        }
        
        self.execution_log.append(result)
        return result

    def execute_reject(self, payment: Payment, action_details: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate reject action on a payment.
        
        Args:
            payment: Payment to reject
            action_details: Details of the rejection
            
        Returns:
            Execution result
        """
        result = {
            "action": "REJECT",
            "payment_id": payment.payment_id,
            "action_details": action_details,
            "status": "SUCCESS",  # Reject always succeeds
            "message": "Payment rejected successfully",
            "simulated": True,
        }
        
        self.execution_log.append(result)
        return result

    def execute_action(
        self,
        payment: Payment,
        action_type: Literal["REPAIR", "REROUTE", "RETRY", "REJECT", "APPROVE"],
        action_details: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Execute any action based on type.
        
        Args:
            payment: Payment to act on
            action_type: Type of action
            action_details: Action-specific details
            
        Returns:
            Execution result
        """
        action_map = {
            "REPAIR": self.execute_repair,
            "REROUTE": self.execute_reroute,
            "RETRY": self.execute_retry,
            "APPROVE": self.execute_approve,
            "REJECT": self.execute_reject,
        }
        
        handler = action_map.get(action_type)
        if handler:
            return handler(payment, action_details)
        else:
            return {
                "action": action_type,
                "payment_id": payment.payment_id,
                "status": "FAILED",
                "message": f"Unknown action type: {action_type}",
                "simulated": True,
            }

    def _get_repair_message(self, success: bool, details: Dict[str, Any]) -> str:
        if success:
            return f"Successfully repaired payment: {details.get('description', 'Applied fix')}"
        return "Repair action failed - manual intervention required"

    def _get_reroute_message(self, success: bool, details: Dict[str, Any]) -> str:
        if success:
            route = details.get('route', 'alternate route')
            return f"Successfully rerouted payment via {route}"
        return "Reroute action failed - unable to find alternative path"

    def _get_retry_message(self, success: bool) -> str:
        if success:
            return "Payment retry successful"
        return "Retry failed - gateway still unavailable"

    def _get_approve_message(self, success: bool) -> str:
        if success:
            return "Payment approved and released for processing"
        return "Approval failed - additional review required"

    def get_execution_log(self) -> list:
        """Get log of all executed actions.
        
        Returns:
            List of execution results
        """
        return self.execution_log.copy()

    def clear_log(self) -> None:
        """Clear execution log."""
        self.execution_log.clear()

