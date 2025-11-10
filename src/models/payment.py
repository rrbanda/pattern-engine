"""Payment and ManualAction data models."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class Payment(BaseModel):
    """Represents a payment transaction."""

    payment_id: str
    amount: float
    currency: str = "USD"
    source_account: str
    destination_account: str
    counterparty_name: str
    counterparty_country: str
    payment_type: Literal["SWIFT", "ACH", "SEPA", "WIRE", "FEDWIRE", "RTP", "CHAPS"]
    status: Literal["PENDING", "FAILED", "COMPLETED", "REJECTED"]
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    timestamp: datetime
    business_day: str  # Monday-Sunday
    hour_of_day: int = Field(ge=0, le=23)
    is_new_counterparty: bool = False
    is_high_value: bool = False

    def to_dict(self) -> dict:
        """Convert to dictionary with serializable datetime."""
        data = self.model_dump()
        data["timestamp"] = self.timestamp.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Payment":
        """Create from dictionary with datetime parsing."""
        if isinstance(data.get("timestamp"), str):
            data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)


class ManualAction(BaseModel):
    """Represents a manual intervention on a payment."""

    action_id: str
    payment_id: str
    action_type: Literal["REPAIR", "REROUTE", "RETRY", "REJECT", "APPROVE"]
    action_details: str
    reason: str
    outcome: Literal["SUCCESS", "FAILED"]
    operator: str
    timestamp: datetime
    time_spent_minutes: int = 5

    def to_dict(self) -> dict:
        """Convert to dictionary with serializable datetime."""
        data = self.model_dump()
        data["timestamp"] = self.timestamp.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "ManualAction":
        """Create from dictionary with datetime parsing."""
        if isinstance(data.get("timestamp"), str):
            data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)

