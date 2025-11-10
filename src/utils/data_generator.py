"""Synthetic data generation for demo purposes."""

import random
from datetime import datetime, timedelta
from typing import List, Tuple

from ..models.payment import ManualAction, Payment


class DataGenerator:
    """Generates synthetic payment and manual action data."""

    # Expanded error scenarios - 14 different patterns for compelling demo
    ERROR_SCENARIOS = [
        {
            "error_code": "ERR_MISSING_INFO",
            "error_message": "Missing beneficiary bank details",
            "action_type": "REPAIR",
            "action_details": "Added beneficiary bank SWIFT code",
            "reason": "Missing required SWIFT code for international transfer",
        },
        {
            "error_code": "ERR_INVALID_ACCOUNT",
            "error_message": "Destination account validation failed",
            "action_type": "REPAIR",
            "action_details": "Corrected destination account number",
            "reason": "Account number had invalid check digit",
        },
        {
            "error_code": "ERR_TIMEOUT",
            "error_message": "Payment gateway timeout",
            "action_type": "RETRY",
            "action_details": "Retried payment after gateway recovery",
            "reason": "Gateway was temporarily unavailable",
        },
        {
            "error_code": "ERR_ROUTING",
            "error_message": "Unable to determine routing path",
            "action_type": "REROUTE",
            "action_details": "Routed via correspondent bank",
            "reason": "Direct routing path unavailable for destination country",
        },
        {
            "error_code": "ERR_COMPLIANCE",
            "error_message": "Additional compliance review required",
            "action_type": "APPROVE",
            "action_details": "Reviewed and approved after compliance check",
            "reason": "High value transaction to new counterparty",
        },
        {
            "error_code": "ERR_DUPLICATE",
            "error_message": "Potential duplicate payment detected",
            "action_type": "REJECT",
            "action_details": "Rejected as duplicate",
            "reason": "Same amount and destination within 24 hours",
        },
        {
            "error_code": "ERR_SANCTIONS",
            "error_message": "Sanctions screening alert triggered",
            "action_type": "APPROVE",
            "action_details": "Manual screening confirmed - no match, approved",
            "reason": "Name similarity to sanctioned entity - false positive",
        },
        {
            "error_code": "ERR_INSUFFICIENT_FUNDS",
            "error_message": "Source account has insufficient funds",
            "action_type": "RETRY",
            "action_details": "Delayed payment until funds available",
            "reason": "Waiting for incoming transfer to clear",
        },
        {
            "error_code": "ERR_INVALID_CURRENCY",
            "error_message": "Currency conversion rate unavailable",
            "action_type": "REPAIR",
            "action_details": "Updated with current exchange rate",
            "reason": "Currency pair not in cache, manually sourced rate",
        },
        {
            "error_code": "ERR_BANK_CLOSED",
            "error_message": "Destination bank not reachable",
            "action_type": "RETRY",
            "action_details": "Retried during destination bank business hours",
            "reason": "Payment attempted outside business hours",
        },
        {
            "error_code": "ERR_FORMAT",
            "error_message": "Invalid payment format for destination",
            "action_type": "REPAIR",
            "action_details": "Reformatted payment to destination bank requirements",
            "reason": "Destination required ISO20022 format",
        },
        {
            "error_code": "ERR_LIMIT_EXCEEDED",
            "error_message": "Transaction exceeds daily limit",
            "action_type": "APPROVE",
            "action_details": "Elevated approval for limit override",
            "reason": "Legitimate high-value business transaction",
        },
        {
            "error_code": "ERR_ACCOUNT_CLOSED",
            "error_message": "Destination account has been closed",
            "action_type": "REJECT",
            "action_details": "Rejected - requested updated account from customer",
            "reason": "Account closed by destination bank",
        },
        {
            "error_code": "ERR_FRAUD_ALERT",
            "error_message": "Fraud detection system flagged transaction",
            "action_type": "APPROVE",
            "action_details": "Verified with customer and approved",
            "reason": "Unusual transaction pattern - customer confirmed legitimate",
        },
    ]

    PAYMENT_TYPES = ["SWIFT", "ACH", "SEPA", "WIRE", "FEDWIRE", "RTP", "CHAPS"]
    COUNTRIES = ["US", "UK", "DE", "FR", "JP", "SG", "AU", "CA", "CH", "NL", "BR", "IN", "KR", "SE", "AE"]
    BUSINESS_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    OPERATORS = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry"]

    @classmethod
    def generate_historical_data(
        cls, num_payments: int = None, error_rate: float = None, success_rate: float = None
    ) -> Tuple[List[Payment], List[ManualAction]]:
        """Generate historical payments with manual actions.
        
        Args:
            num_payments: Number of historical payments to generate (uses config if None)
            error_rate: Probability of payment errors (uses config if None)
            success_rate: Success rate of manual actions (uses config if None)
            
        Returns:
            Tuple of (payments, manual_actions)
        """
        # Load config if values not provided
        if num_payments is None or error_rate is None or success_rate is None:
            from .config import get_config
            config = get_config()
            if num_payments is None:
                num_payments = config.data_generation.num_historical_payments
            if error_rate is None:
                error_rate = config.data_generation.error_rate
            if success_rate is None:
                success_rate = config.data_generation.success_rate
        
        payments = []
        actions = []
        base_date = datetime.now() - timedelta(days=90)

        for i in range(num_payments):
            # Generate payment
            payment_date = base_date + timedelta(
                days=random.randint(0, 89),
                hours=random.randint(8, 18),
            )
            
            amount = random.choice([
                random.uniform(100, 1000),      # Small
                random.uniform(1000, 10000),    # Medium
                random.uniform(10000, 100000),  # Large
            ])
            
            is_high_value = amount > 50000
            is_new_counterparty = random.random() < 0.3
            payment_type = random.choice(cls.PAYMENT_TYPES)
            
            # Some payments have errors requiring manual intervention
            has_error = random.random() < error_rate
            
            if has_error:
                scenario = random.choice(cls.ERROR_SCENARIOS)
                status = "FAILED"
                error_code = scenario["error_code"]
                error_message = scenario["error_message"]
            else:
                status = "COMPLETED"
                error_code = None
                error_message = None

            payment = Payment(
                payment_id=f"PAY-{i+1:05d}",
                amount=round(amount, 2),
                currency="USD",
                source_account=f"ACC-{random.randint(1000, 9999)}",
                destination_account=f"ACC-{random.randint(1000, 9999)}",
                counterparty_name=f"Company-{random.randint(1, 100)}",
                counterparty_country=random.choice(cls.COUNTRIES),
                payment_type=payment_type,
                status=status,
                error_code=error_code,
                error_message=error_message,
                timestamp=payment_date,
                business_day=payment_date.strftime("%A"),
                hour_of_day=payment_date.hour,
                is_new_counterparty=is_new_counterparty,
                is_high_value=is_high_value,
            )
            payments.append(payment)

            # Generate manual action if payment failed
            if has_error:
                action_date = payment_date + timedelta(minutes=random.randint(5, 60))
                outcome = "SUCCESS" if random.random() < success_rate else "FAILED"
                
                action = ManualAction(
                    action_id=f"ACT-{len(actions)+1:05d}",
                    payment_id=payment.payment_id,
                    action_type=scenario["action_type"],
                    action_details=scenario["action_details"],
                    reason=scenario["reason"],
                    outcome=outcome,
                    operator=random.choice(cls.OPERATORS),
                    timestamp=action_date,
                    time_spent_minutes=random.randint(3, 15),
                )
                actions.append(action)

        return payments, actions

    @classmethod
    def generate_new_payments(cls, num_payments: int = None, error_rate: float = None) -> List[Payment]:
        """Generate new payments for processing.
        
        Args:
            num_payments: Number of new payments to generate (uses config if None)
            error_rate: Probability of payment errors (uses config if None)
            
        Returns:
            List of new Payment objects
        """
        # Load config if values not provided
        if num_payments is None or error_rate is None:
            from .config import get_config
            config = get_config()
            if num_payments is None:
                num_payments = config.data_generation.num_new_payments
            if error_rate is None:
                error_rate = config.data_generation.error_rate * 0.875  # Slightly lower for new
        
        payments = []
        base_date = datetime.now()

        for i in range(num_payments):
            payment_date = base_date + timedelta(
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59),
            )
            
            amount = random.choice([
                random.uniform(100, 1000),
                random.uniform(1000, 10000),
                random.uniform(10000, 100000),
            ])
            
            is_high_value = amount > 50000
            is_new_counterparty = random.random() < 0.3
            payment_type = random.choice(cls.PAYMENT_TYPES)
            
            # Generate some with similar error patterns
            has_error = random.random() < error_rate
            
            if has_error:
                scenario = random.choice(cls.ERROR_SCENARIOS)
                status = "FAILED"
                error_code = scenario["error_code"]
                error_message = scenario["error_message"]
            else:
                status = "PENDING"
                error_code = None
                error_message = None

            payment = Payment(
                payment_id=f"NEW-{i+1:05d}",
                amount=round(amount, 2),
                currency="USD",
                source_account=f"ACC-{random.randint(1000, 9999)}",
                destination_account=f"ACC-{random.randint(1000, 9999)}",
                counterparty_name=f"Company-{random.randint(1, 100)}",
                counterparty_country=random.choice(cls.COUNTRIES),
                payment_type=payment_type,
                status=status,
                error_code=error_code,
                error_message=error_message,
                timestamp=payment_date,
                business_day=payment_date.strftime("%A"),
                hour_of_day=payment_date.hour,
                is_new_counterparty=is_new_counterparty,
                is_high_value=is_high_value,
            )
            payments.append(payment)

        return payments

