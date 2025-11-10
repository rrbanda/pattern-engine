"""Pattern-related data models."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class PatternCondition(BaseModel):
    """A single condition for pattern matching."""

    field: str
    operator: Literal["equals", "not_equals", "greater_than", "less_than", "in", "contains"]
    value: Any
    description: str


class PaymentPattern(BaseModel):
    """A learned pattern from historical data."""

    pattern_id: str
    pattern_name: str
    description: str
    conditions: List[PatternCondition]
    recommended_action: str
    action_details: Dict[str, Any]
    confidence_score: float = Field(ge=0.0, le=1.0)
    support_count: int
    success_rate: float = Field(ge=0.0, le=1.0)
    example_payment_ids: List[str]
    reasoning: str
    created_at: datetime

    def to_dict(self) -> dict:
        """Convert to dictionary with serializable datetime."""
        data = self.model_dump()
        data["created_at"] = self.created_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "PaymentPattern":
        """Create from dictionary with datetime parsing."""
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        return cls(**data)


class PatternMatch(BaseModel):
    """Result of matching a payment against patterns."""

    payment_id: str
    matched_pattern_id: Optional[str] = None
    pattern_name: Optional[str] = None
    confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    recommended_action: Optional[str] = None
    action_details: Dict[str, Any] = Field(default_factory=dict)
    reasoning: str = ""
    should_automate: bool = False
    matched_conditions: List[str] = Field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return self.model_dump()

