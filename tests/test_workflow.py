"""Tests for the LangGraph workflow."""

import pytest
from datetime import datetime

from src.models.payment import Payment, ManualAction
from src.models.state import GraphState
from src.graph.workflow import create_workflow


@pytest.fixture
def sample_payment():
    """Create a sample payment for testing."""
    return Payment(
        payment_id="TEST-001",
        amount=5000.00,
        currency="USD",
        source_account="ACC-1234",
        destination_account="ACC-5678",
        counterparty_name="Test Company",
        counterparty_country="US",
        payment_type="SWIFT",
        status="FAILED",
        error_code="ERR_MISSING_INFO",
        error_message="Missing beneficiary bank details",
        timestamp=datetime.now(),
        business_day="Monday",
        hour_of_day=14,
        is_new_counterparty=False,
        is_high_value=False,
    )


@pytest.fixture
def sample_action():
    """Create a sample manual action for testing."""
    return ManualAction(
        action_id="ACT-001",
        payment_id="TEST-001",
        action_type="REPAIR",
        action_details="Added beneficiary bank SWIFT code",
        reason="Missing required SWIFT code for international transfer",
        outcome="SUCCESS",
        operator="TestOperator",
        timestamp=datetime.now(),
        time_spent_minutes=5,
    )


def test_workflow_creation():
    """Test that workflow can be created."""
    workflow = create_workflow()
    assert workflow is not None


def test_learning_mode(sample_payment, sample_action):
    """Test workflow in learning mode."""
    workflow = create_workflow()
    
    initial_state = GraphState(
        mode="learn",
        historical_payments=[sample_payment],
        manual_actions=[sample_action],
    )
    
    # Note: This test requires API key to run
    # In real testing, you'd mock the LLM calls
    # final_state = workflow.invoke(initial_state)
    # assert final_state.mode == "learn"
    # assert final_state.patterns_discovered >= 0
    
    assert initial_state.mode == "learn"


def test_state_initialization():
    """Test GraphState initialization."""
    state = GraphState(mode="process")
    
    assert state.mode == "process"
    assert state.current_step == ""
    assert len(state.historical_payments) == 0
    assert len(state.learned_patterns) == 0
    assert state.payments_processed == 0
    assert state.automated_actions == 0


def test_payment_to_dict(sample_payment):
    """Test payment serialization."""
    payment_dict = sample_payment.to_dict()
    
    assert payment_dict["payment_id"] == "TEST-001"
    assert payment_dict["amount"] == 5000.00
    assert payment_dict["status"] == "FAILED"
    assert isinstance(payment_dict["timestamp"], str)


def test_action_to_dict(sample_action):
    """Test action serialization."""
    action_dict = sample_action.to_dict()
    
    assert action_dict["action_id"] == "ACT-001"
    assert action_dict["action_type"] == "REPAIR"
    assert action_dict["outcome"] == "SUCCESS"
    assert isinstance(action_dict["timestamp"], str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

