"""Payment Processing page."""

import streamlit as st
from datetime import datetime
from typing import Dict, Any, List, Optional

from streamlit_ui.api_client import get_api_client
from streamlit_ui.config import get_config
from streamlit_ui.components.metrics import display_processing_metrics, display_execution_result
from src.utils.neo4j_client import get_neo4j_client


def render():
    """Render the Payment Processing page."""
    
    # Custom CSS to make form fields smaller
    st.markdown("""
        <style>
        /* Compact form inputs */
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input {
            height: 2.2rem !important;
            padding: 0.3rem 0.5rem !important;
            font-size: 0.9rem !important;
        }
        
        .stSelectbox > div > div > div,
        .stSelectbox select {
            height: 2.2rem !important;
            min-height: 2.2rem !important;
            padding: 0.3rem 0.5rem !important;
            font-size: 0.9rem !important;
        }
        
        /* Compact labels */
        .stTextInput > label,
        .stNumberInput > label,
        .stSelectbox > label,
        .stCheckbox > label {
            font-size: 0.85rem !important;
            margin-bottom: 0.2rem !important;
        }
        
        /* Reduce space between form elements */
        .element-container {
            margin-bottom: 0.3rem !important;
        }
        
        /* Compact checkboxes */
        .stCheckbox {
            margin-top: 1.5rem !important;
        }
        
        /* Compact radio buttons */
        .stRadio > div {
            gap: 0.5rem !important;
        }
        
        /* Make expanders more compact */
        .streamlit-expanderHeader {
            padding: 0.4rem !important;
            font-size: 0.9rem !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Compact header - pushed to top
    st.markdown("""
        <div style='margin-top: -1rem;'>
            <h2 style='margin-bottom: 0.2rem; margin-top: 0;'>⚠️ Payment Anomaly Detection</h2>
            <p style='color: #888; font-size: 0.9rem; margin-top: 0; margin-bottom: 0.3rem;'>
                Monitor outgoing payments for deviations from normal behavior
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Collapsible instructions - minimal spacing
    with st.expander("ℹ️ How this works", expanded=False):
        st.markdown("""
        **System Workflow:**
        1. 📤 Submit an **outgoing payment** for monitoring
        2. 🔍 System analyzes it against learned normal patterns
        3. ⚠️ If deviates significantly → Flags as anomaly with risk assessment
        4.  If within normal range → Approved for processing
        
        **💡 Try This:** Change amount to **$500,000** or mark as **new counterparty** to trigger anomaly detection!
        """)
    
    config = get_config()
    
    # Inline configuration in two compact columns - minimal gap
    col1, col2 = st.columns(2, gap="small")
    with col1:
        with st.expander("⚙️ Configuration", expanded=False):
            st.write(f"**Confidence Threshold:** {config.pattern_matching_confidence_threshold:.0%}")
            st.write(f"**Min Success Rate:** {config.pattern_matching_min_success_rate:.0%}")
    with col2:
        with st.expander("🔗 API Settings", expanded=False):
            st.write(f"**API URL:** `{config.api_url}`")
            st.write(f"**Timeout:** {config.api_timeout}s")
    
    # Payment input form - extremely tight spacing
    st.markdown("""
        <h3 style='margin-top: 1rem; margin-bottom: 0.15rem; font-size: 1.2rem;'>💳 Payment Details</h3>
    """, unsafe_allow_html=True)
    
    payment = create_payment_form()
    
    if payment:
        # Analysis button - minimal spacing
        st.markdown("<div style='margin: 0.3rem 0 0.2rem 0;'></div>", unsafe_allow_html=True)
        if st.button("🔍 Analyze for Anomalies", type="primary", use_container_width=True, key="analyze_btn"):
            # Clear any previous results before starting new analysis
            st.session_state.show_results_modal = False
            st.session_state.processing_results = None
            process_payment(payment)
    
    # Display results modal if available
    if 'processing_results' in st.session_state and st.session_state.processing_results:
        if st.session_state.get('show_results_modal', False):
            show_results_modal()


def get_payments_from_database() -> List[Dict[str, Any]]:
    """Query Neo4j for available payments."""
    try:
        client = get_neo4j_client()
        
        query = """
        MATCH (p:Payment)
        OPTIONAL MATCH (p)-[:TO_COUNTERPARTY]->(cp:Counterparty)
        OPTIONAL MATCH (cp)-[:IN_COUNTRY]->(c:Country)
        RETURN p.payment_id as payment_id,
               p.amount as amount,
               p.currency as currency,
               p.payment_type as payment_type,
               p.status as status,
               p.error_code as error_code,
               p.error_message as error_message,
               p.source_account as source_account,
               p.destination_account as destination_account,
               cp.name as counterparty_name,
               c.name as counterparty_country,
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
    
    # Input mode selector - extremely tight spacing, no redundant header
    input_mode = st.radio(
        "Choose input method:",
        ["📝 Enter Manually", "💾 Load from Database"],
        horizontal=True,
        help="Load existing payment from database or enter new details",
        label_visibility="collapsed"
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
                    st.success(f"✓ Loaded: {selected_payment.get('payment_id')}")
                    
                    # Show preview - compact
                    col_p1, col_p2, col_p3, col_p4 = st.columns(4, gap="small")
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
    
    # Ultra-compact 4-column layout
    col1, col2, col3, col4 = st.columns(4, gap="small")
    
    with col1:
        default_id = selected_payment.get('payment_id', f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}") if selected_payment else f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}"
        payment_id = st.text_input("Payment ID*", value=default_id)
        
        currencies = ["USD", "EUR", "GBP", "JPY"]
        default_currency = selected_payment.get('currency', 'USD') if selected_payment else 'USD'
        currency_idx = currencies.index(default_currency) if default_currency in currencies else 0
        currency = st.selectbox("Currency*", currencies, index=currency_idx)
    
    with col2:
        default_amount = float(selected_payment.get('amount', 1000.0)) if selected_payment else 1000.0
        amount = st.number_input("Amount ($)*", min_value=0.0, value=default_amount, step=100.0)
        
        payment_types = ["WIRE", "ACH", "SWIFT", "SEPA"]
        default_type = selected_payment.get('payment_type', 'WIRE') if selected_payment else 'WIRE'
        type_idx = payment_types.index(default_type) if default_type in payment_types else 0
        payment_type = st.selectbox("Type*", payment_types, index=type_idx)
    
    with col3:
        default_cp = selected_payment.get('counterparty_name', 'Company-30') if selected_payment else 'Company-30'
        counterparty_name = st.text_input("Counterparty*", value=default_cp or "Company-30")
        
        statuses = ["FAILED", "PENDING", "COMPLETED"]
        default_status = selected_payment.get('status', 'FAILED') if selected_payment else 'FAILED'
        status_idx = statuses.index(default_status) if default_status in statuses else 0
        status = st.selectbox("Status*", statuses, index=status_idx)
    
    with col4:
        default_country = selected_payment.get('counterparty_country', 'US') if selected_payment else 'US'
        counterparty_country = st.text_input("Country*", value=default_country or "US")
        
        error_codes = ["ERR_ROUTING", "ERR_TIMEOUT", "ERR_COMPLIANCE", "ERR_SANCTIONS"]
        default_error = selected_payment.get('error_code') if selected_payment else 'ERR_ROUTING'
        default_error = default_error or 'ERR_ROUTING'
        error_idx = error_codes.index(default_error) if default_error in error_codes else 0
        error_code = st.selectbox("Error*", error_codes, index=error_idx)
    
    # Compact single row for flags only
    col5, col6 = st.columns([1, 1], gap="medium")
    with col5:
        default_new = selected_payment.get('is_new_counterparty', False) if selected_payment else False
        is_new_counterparty = st.checkbox("New Counterparty", value=bool(default_new))
    with col6:
        default_high = selected_payment.get('is_high_value', amount > 100000) if selected_payment else (amount > 100000)
        is_high_value = st.checkbox("High Value (>$100K)", value=bool(default_high))
    
    # Defaults for hidden fields - using sensible values
    default_src = selected_payment.get('source_account', 'ACC001') if selected_payment else 'ACC001'
    source_account = default_src or "ACC001"
    default_dst = selected_payment.get('destination_account', 'ACC002') if selected_payment else 'ACC002'
    destination_account = default_dst or "ACC002"
    default_msg = selected_payment.get('error_message') if selected_payment else 'Invalid routing'
    error_message = default_msg or "Invalid routing"
    default_day = selected_payment.get('business_day', 'Tuesday') if selected_payment else 'Tuesday'
    business_day = default_day or "Tuesday"
    default_hour = selected_payment.get('hour_of_day', 10) if selected_payment else 10
    hour_of_day = int(default_hour) if default_hour else 10
    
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
            
            # Store results and trigger modal
            st.session_state.processing_results = final_state
            st.session_state.show_results_modal = True
            
            # Trigger rerun
            st.rerun()
    
    except Exception as e:
        status_container.error(f" Error: {str(e)}")
        st.error("Make sure the agentic platform API server is running on the configured port")


@st.dialog("📊 Processing Results", width="large")
def show_results_modal():
    """Show processing results in a modal dialog."""
    state = st.session_state.processing_results
    display_processing_results_compact(state)
    
    # Close button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("✕ Close", use_container_width=True, type="primary", key="close_modal_btn"):
            # Clear modal state and results
            st.session_state.show_results_modal = False
            st.session_state.processing_results = None
            st.rerun()


def display_processing_results_compact(state: Dict[str, Any]):
    """Display processing results in compact modal format."""
    
    # Handle both nested and flat state structures
    if 'values' in state:
        values = state['values']
    else:
        values = state
    
    # STEP 1: Anomaly Detection (ALWAYS runs first)
    st.markdown("""
        <h3 style='margin-top: 0; margin-bottom: 0.5rem; font-size: 1.1rem;'>🔍 Step 1: Anomaly Detection</h3>
    """, unsafe_allow_html=True)
    
    from ..components.metrics import display_anomaly_results
    
    anomaly_results = values.get('anomaly_detection_results', [])
    high_risk_payments = values.get('high_risk_payments', [])
    
    if anomaly_results:
        # Show anomaly detection ran - compact metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'>Payments Analyzed</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0;'>{len(anomaly_results)}</p>", unsafe_allow_html=True)
        with col2:
            st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'>🚨 High-Risk Flagged</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0; color: #F44336;'>{len(high_risk_payments)}</p>", unsafe_allow_html=True)
        with col3:
            safe = len(anomaly_results) - len(high_risk_payments)
            st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'> Safe to Process</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0; color: #00C853;'>{safe}</p>", unsafe_allow_html=True)
        
        # Show detailed anomaly results in compact expander
        with st.expander("📋 View Detailed Analysis", expanded=False):
            # Show individual payment details
            for i, result in enumerate(anomaly_results):
                payment_id = result.get('payment_id', 'N/A')
                # Get amount from high_risk_payments or new_payments (since result doesn't have it)
                amount = 0
                for p in high_risk_payments + values.get('new_payments', []):
                    if p.get('payment_id') == payment_id:
                        amount = p.get('amount', 0)
                        break
                risk_level = result.get('risk_level', 'UNKNOWN')
                anomaly_score = result.get('anomaly_score', 0)
                requires_review = result.get('requires_manual_review', False)
                
                # Color based on risk
                if risk_level == 'HIGH':
                    icon = "🔴"
                    color = "#F44336"
                elif risk_level == 'MEDIUM':
                    icon = "🟡"
                    color = "#FFA726"
                else:
                    icon = "🟢"
                    color = "#00C853"
                
                st.markdown(f"""
                    <div style='background: rgba(128, 128, 128, 0.05); padding: 0.8rem; border-radius: 6px; 
                                border-left: 3px solid {color}; margin: 0.5rem 0;'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <div>
                                <span style='font-weight: bold; font-size: 0.95rem;'>{icon} {payment_id}</span>
                                <span style='color: #888; margin-left: 1rem; font-size: 0.85rem;'>${amount:,.2f}</span>
                            </div>
                            <div style='text-align: right;'>
                                <div style='font-size: 0.75rem; color: #888;'>Risk Level</div>
                                <div style='font-weight: bold; color: {color};'>{risk_level}</div>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                # Show details in nested expander
                with st.expander(f"View {payment_id} Details"):
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Anomaly Score", f"{anomaly_score:.3f}")
                    with col2:
                        st.metric("Manual Review", "YES" if requires_review else "NO")
                    with col3:
                        sanctions = result.get('is_sanctioned', False)
                        st.metric("Sanctions", "⚠️ BLOCKED" if sanctions else "✅ Clear")
                    
                    # Reasoning
                    reasoning = result.get('reasoning', '')
                    if reasoning:
                        st.markdown("**🔍 Analysis:**")
                        st.info(reasoning)
                    
                    # Specific anomalies detected
                    anomalies = result.get('anomalies', [])
                    if anomalies:
                        st.markdown("**⚠️ Detected Anomalies:**")
                        for anomaly in anomalies:
                            st.markdown(f"- {anomaly}")
                    
                    # Baseline comparison
                    baseline_info = result.get('baseline_comparison', {})
                    if baseline_info:
                        st.markdown("**📊 vs Normal Behavior:**")
                        st.json(baseline_info)
    else:
        st.caption("ℹ️ Anomaly detection did not run (learning mode or disabled)")
    
    st.markdown("<div style='margin: 1rem 0;'></div>", unsafe_allow_html=True)
    
    # STEP 2: Failure Remediation (only if payments had errors)
    execution_results = values.get('execution_results', [])
    current_match = values.get('current_match')
    payments_processed = values.get('payments_processed', 0)
    
    # Always show this section with metrics
    st.markdown("""
        <h3 style='margin-top: 0; margin-bottom: 0.5rem; font-size: 1.1rem;'>⚡ Failure Remediation</h3>
    """, unsafe_allow_html=True)
    
    # Overall metrics for remediation
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'>Payments Processed</p>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0;'>{payments_processed}</p>", unsafe_allow_html=True)
    
    with col2:
        automated_count = len([r for r in execution_results if r.get('success')]) if execution_results else 0
        st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'> Automated</p>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0; color: #00C853;'>{automated_count}</p>", unsafe_allow_html=True)
        st.caption("Success")
    
    with col3:
        manual_count = payments_processed - automated_count
        st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'>⚠️ Manual Fallback</p>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0; color: #FFA726;'>{manual_count}</p>", unsafe_allow_html=True)
        st.caption("Conservative")
    
    with col4:
        auto_rate = (automated_count / payments_processed * 100) if payments_processed > 0 else 0
        st.markdown("<p style='font-size: 0.75rem; color: #888; margin: 0;'>Automation Rate</p>", unsafe_allow_html=True)
        st.markdown(f"<p style='font-size: 1.8rem; font-weight: bold; margin: 0.2rem 0;'>{auto_rate:.0f}%</p>", unsafe_allow_html=True)
    
    # Detailed remediation info in expander
    if execution_results or current_match:
        with st.expander("📋 View Remediation Details", expanded=False):
            if current_match:
                st.markdown("**Pattern Match:**")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"Pattern: {current_match.get('pattern_name', 'N/A')}")
                with col2:
                    st.write(f"Confidence: {current_match.get('confidence', 0):.0%}")
                with col3:
                    automated = current_match.get('should_automate', False)
                    st.write(f"Decision: {'Automate' if automated else 'Manual Review'}")
                
                reasoning = current_match.get('reasoning', '')
                if reasoning:
                    st.caption(f"Reasoning: {reasoning}")
            
            if execution_results:
                st.markdown("**Execution Results:**")
                for result in execution_results:
                    display_execution_result(result)
    
    st.markdown("<div style='margin: 1rem 0;'></div>", unsafe_allow_html=True)
    
    # Overall Metrics Summary - compact
    st.markdown("""
        <h3 style='margin-top: 0; margin-bottom: 0.5rem; font-size: 1.1rem;'>📈 Overall Metrics</h3>
    """, unsafe_allow_html=True)
    display_processing_metrics(state)

