"""CSV data loading utilities."""

from datetime import datetime
from pathlib import Path
from typing import List

import pandas as pd

from ..models.payment import ManualAction, Payment


class DataLoader:
    """Loads payment and action data from CSV files."""

    @staticmethod
    def load_payments(csv_path: str) -> List[Payment]:
        """Load payments from CSV file.
        
        Args:
            csv_path: Path to payments CSV file
            
        Returns:
            List of Payment objects
        """
        if not Path(csv_path).exists():
            return []
        
        df = pd.read_csv(csv_path)
        payments = []
        
        for _, row in df.iterrows():
            # Handle NaN values for optional string fields
            error_code = row.get("error_code")
            if pd.isna(error_code):
                error_code = None
                
            error_message = row.get("error_message")
            if pd.isna(error_message):
                error_message = None
            
            payment = Payment(
                payment_id=row["payment_id"],
                amount=float(row["amount"]),
                currency=row.get("currency", "USD"),
                source_account=row["source_account"],
                destination_account=row["destination_account"],
                counterparty_name=row["counterparty_name"],
                counterparty_country=row["counterparty_country"],
                payment_type=row["payment_type"],
                status=row["status"],
                error_code=error_code,
                error_message=error_message,
                timestamp=pd.to_datetime(row["timestamp"]),
                business_day=row["business_day"],
                hour_of_day=int(row["hour_of_day"]),
                is_new_counterparty=bool(row.get("is_new_counterparty", False)),
                is_high_value=bool(row.get("is_high_value", False)),
            )
            payments.append(payment)
        
        return payments

    @staticmethod
    def load_manual_actions(csv_path: str) -> List[ManualAction]:
        """Load manual actions from CSV file.
        
        Args:
            csv_path: Path to manual actions CSV file
            
        Returns:
            List of ManualAction objects
        """
        if not Path(csv_path).exists():
            return []
        
        df = pd.read_csv(csv_path)
        actions = []
        
        for _, row in df.iterrows():
            action = ManualAction(
                action_id=row["action_id"],
                payment_id=row["payment_id"],
                action_type=row["action_type"],
                action_details=row["action_details"],
                reason=row["reason"],
                outcome=row["outcome"],
                operator=row["operator"],
                timestamp=pd.to_datetime(row["timestamp"]),
                time_spent_minutes=int(row.get("time_spent_minutes", 5)),
            )
            actions.append(action)
        
        return actions

    @staticmethod
    def save_payments_to_csv(payments: List[Payment], csv_path: str) -> None:
        """Save payments to CSV file.
        
        Args:
            payments: List of Payment objects
            csv_path: Output CSV path
        """
        data = [p.to_dict() for p in payments]
        df = pd.DataFrame(data)
        df.to_csv(csv_path, index=False)

    @staticmethod
    def save_actions_to_csv(actions: List[ManualAction], csv_path: str) -> None:
        """Save manual actions to CSV file.
        
        Args:
            actions: List of ManualAction objects
            csv_path: Output CSV path
        """
        data = [a.to_dict() for a in actions]
        df = pd.DataFrame(data)
        df.to_csv(csv_path, index=False)

