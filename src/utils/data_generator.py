"""Synthetic data generation for demo purposes."""

import random
from datetime import datetime, timedelta
from typing import List, Tuple

from ..models.payment import ManualAction, Payment


class DataGenerator:
    """Generates synthetic payment and manual action data for anomaly detection."""

    # Counterparty profiles for realistic behavior modeling
    COUNTERPARTY_PROFILES = {
        "Enterprise": {
            "typical_amount_range": (50000, 200000),
            "frequency_days": 7,  # Weekly
            "typical_hours": [9, 10, 11, 14, 15, 16],
            "industries": ["Technology", "Manufacturing", "Finance"],
            "risk_rating": "LOW",
        },
        "SMB": {
            "typical_amount_range": (5000, 50000),
            "frequency_days": 14,  # Bi-weekly
            "typical_hours": [10, 11, 14, 15],
            "industries": ["Services", "Retail", "Consulting"],
            "risk_rating": "MEDIUM",
        },
        "Vendor": {
            "typical_amount_range": (1000, 10000),
            "frequency_days": 30,  # Monthly
            "typical_hours": [9, 10, 11, 12, 13],
            "industries": ["Supplies", "Services", "Utilities"],
            "risk_rating": "LOW",
        },
    }

    # Source account profiles
    ACCOUNT_TYPES = {
        "CORPORATE_MAIN": {
            "daily_limit": 500000,
            "monthly_volume": 5000000,
            "typical_hours": [9, 10, 11, 14, 15, 16, 17],
            "risk_level": "LOW",
        },
        "CORPORATE_SUBSIDIARY": {
            "daily_limit": 200000,
            "monthly_volume": 2000000,
            "typical_hours": [10, 11, 14, 15, 16],
            "risk_level": "LOW",
        },
        "DEPARTMENTAL": {
            "daily_limit": 50000,
            "monthly_volume": 500000,
            "typical_hours": [9, 10, 11, 14, 15],
            "risk_level": "MEDIUM",
        },
    }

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
    
    # Sanctioned entities for compliance testing
    SANCTIONED_ENTITIES = [
        {"name": "BadCorp LLC", "country": "XX", "sanction_type": "OFAC", "risk": "HIGH"},
        {"name": "Suspicious Trading Ltd", "country": "YY", "sanction_type": "UN", "risk": "HIGH"},
        {"name": "Blocked Industries Inc", "country": "ZZ", "sanction_type": "EU", "risk": "CRITICAL"},
    ]
    
    @classmethod
    def generate_counterparty_metadata(cls, num_counterparties: int = 100) -> List[dict]:
        """Generate counterparty profile metadata for anomaly detection.
        
        Returns:
            List of counterparty profile dictionaries
        """
        counterparties = []
        
        for i in range(1, num_counterparties + 1):
            # Assign profile type
            if i <= 20:
                profile_type = "Enterprise"
            elif i <= 60:
                profile_type = "SMB"
            else:
                profile_type = "Vendor"
            
            profile = cls.COUNTERPARTY_PROFILES[profile_type]
            
            # Generate relationship start date (1-5 years ago)
            relationship_start = datetime.now() - timedelta(days=random.randint(365, 1825))
            
            counterparty = {
                "name": f"Company-{i}",
                "profile_type": profile_type,
                "industry": random.choice(profile["industries"]),
                "risk_rating": profile["risk_rating"],
                "relationship_start_date": relationship_start,
                "typical_amount_min": profile["typical_amount_range"][0],
                "typical_amount_max": profile["typical_amount_range"][1],
                "typical_frequency_days": profile["frequency_days"],
                "typical_hours": profile["typical_hours"],
                "primary_country": random.choice(cls.COUNTRIES),
                "is_sanctioned": False,
            }
            counterparties.append(counterparty)
        
        return counterparties
    
    @classmethod
    def generate_source_account_metadata(cls, num_accounts: int = 50) -> List[dict]:
        """Generate source account profile metadata.
        
        Returns:
            List of source account profile dictionaries
        """
        accounts = []
        
        for i in range(1, num_accounts + 1):
            # Assign account type
            if i <= 10:
                account_type = "CORPORATE_MAIN"
            elif i <= 30:
                account_type = "CORPORATE_SUBSIDIARY"
            else:
                account_type = "DEPARTMENTAL"
            
            profile = cls.ACCOUNT_TYPES[account_type]
            
            account = {
                "account_id": f"ACC-{1000 + i}",
                "account_type": account_type,
                "daily_limit": profile["daily_limit"],
                "monthly_volume_limit": profile["monthly_volume"],
                "typical_hours": profile["typical_hours"],
                "risk_level": profile["risk_level"],
                "created_date": datetime.now() - timedelta(days=random.randint(730, 2555)),
            }
            accounts.append(account)
        
        return accounts

    @classmethod
    def generate_historical_data(
        cls, 
        num_payments: int = None, 
        error_rate: float = None, 
        success_rate: float = None,
        time_window_days: int = 180,  # 6 months for anomaly detection
        use_realistic_patterns: bool = True
    ) -> Tuple[List[Payment], List[ManualAction]]:
        """Generate historical payments with manual actions.
        
        Args:
            num_payments: Number of historical payments to generate (uses config if None)
            error_rate: Probability of payment errors (uses config if None)
            success_rate: Success rate of manual actions (uses config if None)
            time_window_days: Historical time window in days (default: 180 for 6 months)
            use_realistic_patterns: Use counterparty profiles for realistic behavior
            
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
        base_date = datetime.now() - timedelta(days=time_window_days)
        
        # Generate counterparty profiles for realistic behavior
        if use_realistic_patterns:
            counterparty_profiles = {cp["name"]: cp for cp in cls.generate_counterparty_metadata()}
            source_accounts = {acc["account_id"]: acc for acc in cls.generate_source_account_metadata()}
        else:
            counterparty_profiles = {}
            source_accounts = {}

        for i in range(num_payments):
            # Select counterparty and use profile if available
            counterparty_name = f"Company-{random.randint(1, 100)}"
            
            if use_realistic_patterns and counterparty_name in counterparty_profiles:
                profile = counterparty_profiles[counterparty_name]
                # Use profile-specific amount range
                amount = random.uniform(profile["typical_amount_min"], profile["typical_amount_max"])
                # Use typical hours
                hour = random.choice(profile["typical_hours"])
                # Use primary country most of the time
                if random.random() < 0.8:
                    country = profile["primary_country"]
                else:
                    country = random.choice(cls.COUNTRIES)
            else:
                # Random generation
                amount = random.choice([
                    random.uniform(100, 1000),
                    random.uniform(1000, 10000),
                    random.uniform(10000, 100000),
                ])
                hour = random.randint(0, 23)
                country = random.choice(cls.COUNTRIES)
            
            # Generate payment date
            payment_date = base_date + timedelta(
                days=random.randint(0, time_window_days - 1),
                hours=hour,
                minutes=random.randint(0, 59),
            )
            
            # Select source account
            if source_accounts:
                source_account = random.choice(list(source_accounts.keys()))
            else:
                source_account = f"ACC-{random.randint(1000, 9999)}"
            
            is_high_value = amount > 50000
            is_new_counterparty = random.random() < 0.2  # Reduced from 0.3 for more realistic data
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
                source_account=source_account,
                destination_account=f"ACC-{random.randint(1000, 9999)}",
                counterparty_name=counterparty_name,
                counterparty_country=country,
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

