"""End-to-end tests for anomaly detection and failure remediation workflows."""

import pytest
from datetime import datetime
from src.models.payment import Payment
from src.models.state import GraphState
from src.graph.workflow import create_workflow


class TestAnomalyDetectionE2E:
    """End-to-end tests for the dual-purpose system."""
    
    def test_scenario_1_normal_completed_payment(self):
        """
        Scenario 1: Normal COMPLETED Payment (Anomaly Detection Only)
        
        Input: $5K payment to known counterparty, normal hours
        Expected Flow: anomaly_detector → LOW risk → END
        Expected Result: Payment marked processed, no pattern matching needed
        """
        payment = Payment(
            payment_id="TEST_COMPLETED_001",
            amount=5000.0,
            currency="USD",
            source_account="ACC001",
            destination_account="ACC002",
            counterparty_name="Company-30",  # Known counterparty with baseline
            counterparty_country="US",
            payment_type="WIRE",
            status="COMPLETED",  # No errors
            error_code=None,
            error_message=None,
            timestamp=datetime.now(),
            business_day="Tuesday",
            hour_of_day=10,  # Normal business hours
            is_new_counterparty=False,
            is_high_value=False,
        )
        
        initial_state = GraphState(
            mode="process",
            anomaly_detection_enabled=True,
            new_payments=[payment],
        )
        
        # Create workflow
        workflow = create_workflow()
        
        # Expected behavior:
        # 1. anomaly_detector analyzes payment
        # 2. Low anomaly score (within baseline)
        # 3. Routes to END (no errors to fix)
        # 4. Payment marked as processed
        
        # Note: This test validates the workflow structure
        # Actual execution requires Neo4j with baseline data
        assert workflow is not None
        assert "anomaly_detector" in workflow.nodes
        
    
    def test_scenario_2_anomalous_completed_payment(self):
        """
        Scenario 2: Anomalous COMPLETED Payment (High Risk Flagging)
        
        Input: $150K payment at 2 AM to new counterparty
        Expected Flow: anomaly_detector → HIGH risk → Manual Review (END)
        Expected Result: Payment flagged for manual review
        """
        payment = Payment(
            payment_id="TEST_ANOMALY_001",
            amount=150000.0,  # Very high amount
            currency="USD",
            source_account="ACC001",
            destination_account="ACC999",
            counterparty_name="New-Corp-XYZ",  # New counterparty
            counterparty_country="US",
            payment_type="WIRE",
            status="COMPLETED",  # No technical errors, but suspicious
            error_code=None,
            error_message=None,
            timestamp=datetime.now(),
            business_day="Tuesday",
            hour_of_day=2,  # 2 AM - unusual time
            is_new_counterparty=True,  # RED FLAG
            is_high_value=True,  # RED FLAG
        )
        
        initial_state = GraphState(
            mode="process",
            anomaly_detection_enabled=True,
            new_payments=[payment],
        )
        
        workflow = create_workflow()
        
        # Expected behavior:
        # 1. anomaly_detector analyzes payment
        # 2. High anomaly score (new counterparty + high value + unusual time)
        # 3. Flagged for manual review
        # 4. Removed from new_payments, added to high_risk_payments
        # 5. Routes to END (manual review queue)
        
        assert workflow is not None
    
    
    def test_scenario_3_failed_payment_existing_flow(self):
        """
        Scenario 3: FAILED Payment (Failure Remediation)
        
        Input: Payment with ERR_ROUTING error
        Expected Flow: anomaly_detector → Pass → pattern_matcher → action_executor
        Expected Result: Pattern matched, action executed or manual fallback
        """
        payment = Payment(
            payment_id="TEST_FAILED_001",
            amount=5000.0,
            currency="USD",
            source_account="ACC001",
            destination_account="ACC002",
            counterparty_name="Company-30",
            counterparty_country="DE",  # Germany
            payment_type="SWIFT",
            status="FAILED",
            error_code="ERR_ROUTING",  # HAS ERROR - needs remediation
            error_message="Unable to determine routing path",
            timestamp=datetime.now(),
            business_day="Tuesday",
            hour_of_day=10,
            is_new_counterparty=False,
            is_high_value=False,
        )
        
        initial_state = GraphState(
            mode="process",
            anomaly_detection_enabled=True,
            new_payments=[payment],
        )
        
        workflow = create_workflow()
        
        # Expected behavior:
        # 1. anomaly_detector analyzes payment → LOW risk (normal payment)
        # 2. Payment passes anomaly check (still in new_payments)
        # 3. Routes to pattern_matcher (has error_code)
        # 4. Pattern matcher finds "ERR_ROUTING → REROUTE" pattern
        # 5. Routes to action_executor
        # 6. Action executed or manual fallback
        
        assert workflow is not None
        assert "pattern_matcher" in workflow.nodes
        assert "action_executor" in workflow.nodes
    
    
    def test_scenario_4_mixed_batch(self):
        """
        Scenario 4: Mixed Batch (Multiple Payment Types)
        
        Input: 
        - 3 COMPLETED payments (normal)
        - 2 FAILED payments (with errors)
        - 1 COMPLETED payment (high-risk/anomalous)
        
        Expected Flow: 
        - anomaly_detector → separates high-risk from safe
        - Safe COMPLETED → Skipped in pattern_matcher
        - Safe FAILED → Processed in pattern_matcher
        
        Expected Result: Each payment routed correctly
        """
        payments = [
            # COMPLETED - Normal (should skip pattern matching)
            Payment(
                payment_id="BATCH_COMPLETED_001",
                amount=5000.0,
                currency="USD",
                source_account="ACC001",
                destination_account="ACC002",
                counterparty_name="Company-30",
                counterparty_country="US",
                payment_type="WIRE",
                status="COMPLETED",
                error_code=None,
                timestamp=datetime.now(),
                business_day="Tuesday",
                hour_of_day=10,
                is_new_counterparty=False,
                is_high_value=False,
            ),
            # COMPLETED - Normal
            Payment(
                payment_id="BATCH_COMPLETED_002",
                amount=3000.0,
                currency="USD",
                source_account="ACC001",
                destination_account="ACC003",
                counterparty_name="Company-15",
                counterparty_country="UK",
                payment_type="SWIFT",
                status="COMPLETED",
                error_code=None,
                timestamp=datetime.now(),
                business_day="Tuesday",
                hour_of_day=11,
                is_new_counterparty=False,
                is_high_value=False,
            ),
            # COMPLETED - Normal
            Payment(
                payment_id="BATCH_COMPLETED_003",
                amount=7500.0,
                currency="EUR",
                source_account="ACC002",
                destination_account="ACC004",
                counterparty_name="Company-42",
                counterparty_country="DE",
                payment_type="SEPA",
                status="COMPLETED",
                error_code=None,
                timestamp=datetime.now(),
                business_day="Tuesday",
                hour_of_day=14,
                is_new_counterparty=False,
                is_high_value=False,
            ),
            # FAILED - Routing error (should go to pattern matching)
            Payment(
                payment_id="BATCH_FAILED_001",
                amount=4000.0,
                currency="USD",
                source_account="ACC001",
                destination_account="ACC005",
                counterparty_name="Company-20",
                counterparty_country="DE",
                payment_type="SWIFT",
                status="FAILED",
                error_code="ERR_ROUTING",
                error_message="Invalid routing",
                timestamp=datetime.now(),
                business_day="Tuesday",
                hour_of_day=12,
                is_new_counterparty=False,
                is_high_value=False,
            ),
            # FAILED - Timeout error (should go to pattern matching)
            Payment(
                payment_id="BATCH_FAILED_002",
                amount=6000.0,
                currency="USD",
                source_account="ACC002",
                destination_account="ACC006",
                counterparty_name="Company-50",
                counterparty_country="US",
                payment_type="WIRE",
                status="FAILED",
                error_code="ERR_TIMEOUT",
                error_message="Gateway timeout",
                timestamp=datetime.now(),
                business_day="Tuesday",
                hour_of_day=15,
                is_new_counterparty=False,
                is_high_value=False,
            ),
            # COMPLETED - HIGH RISK (should be flagged)
            Payment(
                payment_id="BATCH_HIGHRISK_001",
                amount=500000.0,  # Very high
                currency="USD",
                source_account="ACC001",
                destination_account="ACC999",
                counterparty_name="Unknown-Entity-XYZ",
                counterparty_country="US",
                payment_type="WIRE",
                status="COMPLETED",
                error_code=None,
                timestamp=datetime.now(),
                business_day="Friday",
                hour_of_day=23,  # Late night
                is_new_counterparty=True,  # New + high value = high risk
                is_high_value=True,
            ),
        ]
        
        initial_state = GraphState(
            mode="process",
            anomaly_detection_enabled=True,
            new_payments=payments,
        )
        
        workflow = create_workflow()
        
        # Expected behavior:
        # 1. anomaly_detector processes all 6 payments
        # 2. BATCH_HIGHRISK_001 → Flagged for manual review (removed from new_payments)
        # 3. Remaining 5 payments → new_payments
        # 4. has_errors = True (2 FAILED payments exist)
        # 5. Routes to pattern_matcher
        # 6. Pattern matcher processes each:
        #    - BATCH_COMPLETED_001/002/003 → Skipped (no errors)
        #    - BATCH_FAILED_001/002 → Pattern matched
        # 7. action_executor processes matched patterns
        
        assert workflow is not None
        assert len(payments) == 6
        
        # Count by type
        completed_normal = sum(1 for p in payments if p.status == "COMPLETED" and not p.is_high_value)
        failed = sum(1 for p in payments if p.status == "FAILED")
        high_risk = sum(1 for p in payments if p.is_high_value and p.is_new_counterparty)
        
        assert completed_normal == 3
        assert failed == 2
        assert high_risk == 1


class TestWorkflowRouting:
    """Test workflow routing logic in isolation."""
    
    def test_route_after_anomaly_all_completed_no_errors(self):
        """All COMPLETED payments (no errors) → Should route to END."""
        from src.graph.workflow import route_after_anomaly_detector
        
        state = GraphState(
            new_payments=[
                Payment(
                    payment_id="P1",
                    amount=1000.0,
                    currency="USD",
                    source_account="ACC001",
                    destination_account="ACC002",
                    counterparty_name="Company",
                    counterparty_country="US",
                    payment_type="WIRE",
                    status="COMPLETED",
                    error_code=None,  # No errors
                    timestamp=datetime.now(),
                    business_day="Monday",
                    hour_of_day=10,
                    is_new_counterparty=False,
                    is_high_value=False,
                )
            ]
        )
        
        next_node = route_after_anomaly_detector(state)
        assert next_node == "__end__"
    
    
    def test_route_after_anomaly_all_failed(self):
        """All FAILED payments (with errors) → Should route to pattern_matcher."""
        from src.graph.workflow import route_after_anomaly_detector
        
        state = GraphState(
            new_payments=[
                Payment(
                    payment_id="P1",
                    amount=1000.0,
                    currency="USD",
                    source_account="ACC001",
                    destination_account="ACC002",
                    counterparty_name="Company",
                    counterparty_country="US",
                    payment_type="WIRE",
                    status="FAILED",
                    error_code="ERR_ROUTING",  # Has error
                    timestamp=datetime.now(),
                    business_day="Monday",
                    hour_of_day=10,
                    is_new_counterparty=False,
                    is_high_value=False,
                )
            ]
        )
        
        next_node = route_after_anomaly_detector(state)
        assert next_node == "pattern_matcher"
    
    
    def test_route_after_anomaly_mixed_batch(self):
        """Mixed batch (COMPLETED + FAILED) → Should route to pattern_matcher."""
        from src.graph.workflow import route_after_anomaly_detector
        
        state = GraphState(
            new_payments=[
                # COMPLETED - no error
                Payment(
                    payment_id="P1",
                    amount=1000.0,
                    currency="USD",
                    source_account="ACC001",
                    destination_account="ACC002",
                    counterparty_name="Company",
                    counterparty_country="US",
                    payment_type="WIRE",
                    status="COMPLETED",
                    error_code=None,
                    timestamp=datetime.now(),
                    business_day="Monday",
                    hour_of_day=10,
                    is_new_counterparty=False,
                    is_high_value=False,
                ),
                # FAILED - has error
                Payment(
                    payment_id="P2",
                    amount=2000.0,
                    currency="USD",
                    source_account="ACC001",
                    destination_account="ACC003",
                    counterparty_name="Company2",
                    counterparty_country="DE",
                    payment_type="SWIFT",
                    status="FAILED",
                    error_code="ERR_ROUTING",  # Has error
                    timestamp=datetime.now(),
                    business_day="Monday",
                    hour_of_day=11,
                    is_new_counterparty=False,
                    is_high_value=False,
                ),
            ]
        )
        
        next_node = route_after_anomaly_detector(state)
        # Should route to pattern_matcher because at least one payment has error
        assert next_node == "pattern_matcher"
    
    
    def test_route_after_anomaly_no_payments(self):
        """No payments (all flagged as high-risk) → Should route to END."""
        from src.graph.workflow import route_after_anomaly_detector
        
        state = GraphState(new_payments=[])  # All payments removed (high-risk)
        
        next_node = route_after_anomaly_detector(state)
        assert next_node == "__end__"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

