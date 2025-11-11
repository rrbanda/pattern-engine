"""Payment Processing page."""

import streamlit as st
from datetime import datetime
from typing import Dict, Any, List, Optional

from ..api_client import get_api_client
from ..config import get_config
from ..components.metrics import display_processing_metrics, display_execution_result
from src.utils.neo4j_client import get_neo4j_client


def render():
    """Render the Payment Processing page."""
    
    st.header("⚠️ Payment Anomaly Detection")
    st.write("Monitor outgoing payments for deviations from normal behavior")
    st.caption("Detect fraud, operational errors, and system misconfigurations in real-time")
    
    # Demo instructions
    st.info("""
    **📋 How this works:**
    1. Submit an **outgoing payment** for monitoring
    2. System analyzes it against learned normal patterns
    3. If deviates significantly → Flags as anomaly with risk assessment
    4. If within normal range → Approved for processing
    
    💡 **Try:** Change amount to $500,000 or new counterparty to trigger anomaly detection!
    """)
    
    config = get_config()
    
    # Display configuration
    with st.expander("⚙️ Configuration"):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Confidence Threshold:** {config.pattern_matching_confidence_threshold:.0%}")
            st.write(f"**Min Success Rate:** {config.pattern_matching_min_success_rate:.0%}")
        with col2:
            st.write(f"**API URL:** `{config.api_url}`")
            st.write(f"**Timeout:** {config.api_timeout}s")
    
    st.divider()
    
    # Payment input form
    st.subheader("💳 Payment Details")
    
    payment = create_payment_form()
    
    if payment:
        st.divider()
        
        # Analysis button
        if st.button("🔍 Analyze for Anomalies", type="primary", use_container_width=True):
            process_payment(payment)
    
    # Display results if available
    if 'processing_results' in st.session_state and st.session_state.processing_results:
        st.divider()
        display_processing_results(st.session_state.processing_results)


def get_payments_from_database() -> List[Dict[str, Any]]:
    """Query Neo4j for available payments."""
    try:
        client = get_neo4j_client()
        
        query = """
        MATCH (p:Payment)
        RETURN p.payment_id as payment_id,
               p.amount as amount,
               p.currency as currency,
               p.payment_type as payment_type,
               p.status as status,
               p.error_code as error_code,
               p.error_message as error_message,
               p.source_account as source_account,
               p.destination_account as destination_account,
               p.counterparty_name as counterparty_name,
               p.counterparty_country as counterparty_country,
               p.timestamp as timestamp,
               p.business_day as business_day,
               p.hour_of_day as hour_of_day,
               p.is_new_counterparty as is_new_counterparty,
               p.is_high_value as is_high_value
        ORDER BY p.timestamp DESC
        LIMIT 100
        """
        
        results = client.execute_read_query(query)
        return results if results else []
    except Exception as e:
        return []


def create_payment_form() -> Dict[str, Any]:
    """Create payment input form with option to load from database."""
    
    st.subheader("Outgoing Payment Details")
    
    # Input mode selector
    input_mode = st.radio(
        "Choose input method:",
        ["📝 Enter Manually", "💾 Load from Database"],
        horizontal=True,
        help="Load existing payment from database or enter new details"
    )
    
    selected_payment = None
    
    # Database loader
    if input_mode == "💾 Load from Database":
        with st.spinner("Loading payments from database..."):
            db_payments = get_payments_from_database()
        
        if db_payments:
            # Create dropdown with payment IDs
            payment_options = {
                "-- Select a payment --": None,
                **{f"{p.get('payment_id', 'Unknown')} - ${p.get('amount', 0):,.0f} ({p.get('status', 'N/A')})": p 
                   for p in db_payments}
            }
            
            selected_label = st.selectbox(
                "Select Payment from Database:",
                list(payment_options.keys()),
                help="Choose a payment to analyze for anomalies"
            )
            
            if selected_label != "-- Select a payment --":
                selected_payment = payment_options[selected_label]
                
                if selected_payment:
                    st.success(f"✓ Loaded payment: {selected_payment.get('payment_id')}")
                    
                    # Show preview
                    col_p1, col_p2, col_p3, col_p4 = st.columns(4)
                    with col_p1:
                        st.metric("💰 Amount", f"${selected_payment.get('amount', 0):,.2f}")
                    with col_p2:
                        st.metric("🏢 Counterparty", selected_payment.get('counterparty_name', 'N/A'))
                    with col_p3:
                        st.metric("📊 Status", selected_payment.get('status', 'N/A'))
                    with col_p4:
                        error_code = selected_payment.get('error_code') or 'None'
                        st.metric("⚠️ Error", str(error_code)[:15])
        else:
            st.warning("⚠️ No payments found in database. Switch to 'Enter Manually' mode.")
            input_mode = "📝 Enter Manually"
    
    st.write("---")
    if input_mode == "📝 Enter Manually":
        st.caption("Enter details of a payment to monitor for anomalies")
    else:
        st.caption("Review and modify loaded payment details if needed")
    
    col1, col2 = st.columns(2)
    
    with col1:
        default_id = selected_payment.get('payment_id', f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}") if selected_payment else f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}"
        payment_id = st.text_input("Payment ID*", value=default_id)
        default_amount = float(selected_payment.get('amount', 1000.0)) if selected_payment else 1000.0
        amount = st.number_input("Amount ($)*", min_value=0.0, value=default_amount, step=100.0)
        
        currencies = ["USD", "EUR", "GBP", "JPY"]
        default_currency = selected_payment.get('currency', 'USD') if selected_payment else 'USD'
        currency_idx = currencies.index(default_currency) if default_currency in currencies else 0
        currency = st.selectbox("Currency*", currencies, index=currency_idx)
        
        payment_types = ["WIRE", "ACH", "SWIFT", "SEPA"]
        default_type = selected_payment.get('payment_type', 'WIRE') if selected_payment else 'WIRE'
        type_idx = payment_types.index(default_type) if default_type in payment_types else 0
        payment_type = st.selectbox("Payment Type*", payment_types, index=type_idx)
    
    with col2:
        statuses = ["FAILED", "PENDING", "ERROR"]
        default_status = selected_payment.get('status', 'FAILED') if selected_payment else 'FAILED'
        status_idx = statuses.index(default_status) if default_status in statuses else 0
        status = st.selectbox("Status*", statuses, index=status_idx)
        
        error_codes = [
            "ERR_ROUTING",
            "ERR_TIMEOUT",
            "ERR_INVALID_ACCOUNT",
            "ERR_COMPLIANCE",
            "ERR_SANCTIONS",
            "ERR_INSUFFICIENT_FUNDS",
            "ERR_DUPLICATE",
            "ERR_LIMIT_EXCEEDED",
            "ERR_ACCOUNT_CLOSED",
            "ERR_INVALID_CURRENCY"
        ]
        default_error = selected_payment.get('error_code') if selected_payment else 'ERR_ROUTING'
        default_error = default_error or 'ERR_ROUTING'  # Handle None
        error_idx = error_codes.index(default_error) if default_error in error_codes else 0
        error_code = st.selectbox("Error Code*", error_codes, index=error_idx)
        
        default_msg = selected_payment.get('error_message') if selected_payment else 'Invalid routing number'
        error_message = st.text_input("Error Message", value=default_msg or "Invalid routing number")
    
    with st.expander("🔧 Additional Details"):
        col3, col4 = st.columns(2)
        
        with col3:
            default_src = selected_payment.get('source_account', 'ACC001') if selected_payment else 'ACC001'
            source_account = st.text_input("Source Account", value=default_src or "ACC001")
            
            default_dst = selected_payment.get('destination_account', 'ACC002') if selected_payment else 'ACC002'
            destination_account = st.text_input("Destination Account", value=default_dst or "ACC002")
            
            default_cp = selected_payment.get('counterparty_name', 'Acme Corp') if selected_payment else 'Acme Corp'
            counterparty_name = st.text_input("Counterparty Name", value=default_cp or "Acme Corp")
        
        with col4:
            default_country = selected_payment.get('counterparty_country', 'US') if selected_payment else 'US'
            counterparty_country = st.text_input("Counterparty Country", value=default_country or "US")
            
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
            default_day = selected_payment.get('business_day', 'Monday') if selected_payment else 'Monday'
            day_idx = days.index(default_day) if default_day in days else 0
            business_day = st.selectbox("Business Day", days, index=day_idx)
            
            default_hour = selected_payment.get('hour_of_day', 10) if selected_payment else 10
            hour_of_day = st.slider("Hour of Day", 0, 23, int(default_hour) if default_hour else 10)
        
        col5, col6 = st.columns(2)
        with col5:
            default_new = selected_payment.get('is_new_counterparty', False) if selected_payment else False
            is_new_counterparty = st.checkbox("New Counterparty", value=bool(default_new))
        with col6:
            default_high = selected_payment.get('is_high_value', amount > 100000) if selected_payment else (amount > 100000)
            is_high_value = st.checkbox("High Value (>$100K)", value=bool(default_high))
    
    # Build payment dict
    payment = {
        "payment_id": payment_id,
        "amount": float(amount),
        "currency": currency,
        "payment_type": payment_type,
        "status": status,
        "error_code": error_code,
        "error_message": error_message,
        "source_account": source_account,
        "destination_account": destination_account,
        "counterparty_name": counterparty_name,
        "counterparty_country": counterparty_country,
        "timestamp": datetime.now().isoformat(),
        "business_day": business_day,
        "hour_of_day": hour_of_day,
        "is_new_counterparty": is_new_counterparty,
        "is_high_value": is_high_value
    }
    
    return payment


def process_payment(payment: Dict[str, Any]):
    """Analyze payment for anomalies using learned normal patterns and display results."""
    
    api_client = get_api_client()
    
    # Create containers
    status_container = st.empty()
    agent_activity = st.expander("🤖 Agent Activity", expanded=True)
    
    try:
        status_container.info("🔄 Analyzing payment for anomalies...")
        
        final_state = None
        
        # Stream results
        with agent_activity:
            activity_log = st.empty()
            activities = []
            
            for event in api_client.run_payment_processing(payment):
                event_type = event.get('_event_type')
                
                if event_type == 'values':
                    final_state = event
                    
                    step = event.get('current_step', '')
                    if step:
                        activities.append(f"✓ {step.replace('_', ' ').title()}")
                        activity_log.text("\n".join(activities[-10:]))
                
                elif event_type == 'metadata':
                    run_id = event.get('run_id', 'unknown')
                    activities.append(f"▶ Run started: {run_id[:8]}...")
                    activity_log.text("\n".join(activities[-10:]))
                
                elif event_type == 'error':
                    error_msg = event.get('message', 'Unknown error')
                    st.error(f" Error: {error_msg}")
                    return
        
        # Success
        if final_state:
            status_container.success(" Analysis complete!")
            
            # Store results
            st.session_state.processing_results = final_state
            
            # Trigger rerun
            st.rerun()
    
    except Exception as e:
        status_container.error(f" Error: {str(e)}")
        st.error("Make sure the agentic platform API server is running on the configured port")


def display_processing_results(state: Dict[str, Any]):
    """Display processing results in workflow order."""
    
    st.subheader("📊 Processing Results")
    
    # Handle both nested and flat state structures
    if 'values' in state:
        values = state['values']
    else:
        values = state
    
    # STEP 1: Anomaly Detection (ALWAYS runs first)
    st.subheader("🔍 Step 1: Anomaly Detection")
    from ..components.metrics import display_anomaly_results
    
    anomaly_results = values.get('anomaly_detection_results', [])
    high_risk_payments = values.get('high_risk_payments', [])
    
    if anomaly_results:
        # Show anomaly detection ran
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Payments Analyzed", len(anomaly_results))
        with col2:
            st.metric("🚨 High-Risk Flagged", len(high_risk_payments))
        with col3:
            safe = len(anomaly_results) - len(high_risk_payments)
            st.metric("✅ Safe to Process", safe)
        
        # Show detailed anomaly results
        display_anomaly_results(state)
    else:
        st.info("ℹ️ Anomaly detection did not run (learning mode or disabled)")
    
    st.divider()
    
    # STEP 2: Failure Remediation (only if payments had errors)
    execution_results = values.get('execution_results', [])
    current_match = values.get('current_match')
    
    if execution_results or current_match:
        st.subheader("⚡ Step 2: Failure Remediation")
        st.caption("For payments that passed anomaly checks but had errors")
        
        # Pattern match details
        if current_match:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Pattern", current_match.get('pattern_name', 'N/A'))
            with col2:
                st.metric("Confidence", f"{current_match.get('confidence', 0):.0%}")
            with col3:
                automated = current_match.get('should_automate', False)
                st.metric("Decision", "Automate" if automated else "Manual Review")
            
            reasoning = current_match.get('reasoning', '')
            if reasoning:
                st.write("**Reasoning:**")
                st.info(reasoning)
        
        # Execution details
        if execution_results:
            st.write("**Execution Results:**")
            for result in execution_results:
                display_execution_result(result)
    
    st.divider()
    
    # Overall Metrics Summary
    st.subheader("📈 Overall Metrics")
    display_processing_metrics(state)

