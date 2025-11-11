"""Components for displaying metrics."""

import streamlit as st
from typing import Dict, Any


def display_processing_metrics(state: Dict[str, Any]):
    """Display payment processing metrics including anomaly detection."""
    
    values = state.get('values', {})
    
    # Anomaly Detection Metrics (if enabled)
    anomalies_detected = values.get('anomalies_detected', 0)
    high_risk_flagged = values.get('high_risk_flagged', 0)
    
    if anomalies_detected > 0 or high_risk_flagged > 0:
        st.subheader("🔍 Anomaly Detection")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Anomalies Detected", anomalies_detected, 
                     help="Payments with unusual patterns")
        
        with col2:
            st.metric("High-Risk Flagged", high_risk_flagged, 
                     delta="Manual Review Required", delta_color="inverse")
        
        with col3:
            analyzed = values.get('payments_processed', 0) + high_risk_flagged
            if analyzed > 0:
                detection_rate = (anomalies_detected / analyzed) * 100
                st.metric("Detection Rate", f"{detection_rate:.1f}%",
                         help="% of payments flagged as anomalous")
        
        st.divider()
    
    # Failure Remediation Metrics
    st.subheader("⚡ Failure Remediation")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        processed = values.get('payments_processed', 0)
        st.metric("Payments Processed", processed)
    
    with col2:
        automated = values.get('automated_actions', 0)
        st.metric("Automated", automated, delta="Success")
    
    with col3:
        manual = values.get('manual_fallbacks', 0)
        st.metric("Manual Fallback", manual, delta="Conservative")
    
    with col4:
        total = processed if processed > 0 else 1
        auto_rate = (automated / total) * 100
        st.metric("Automation Rate", f"{auto_rate:.0f}%")


def display_execution_result(result: Dict[str, Any]):
    """Display execution result details."""
    
    status = result.get('status', 'UNKNOWN')
    
    if status == 'SUCCESS':
        st.success(f" Execution: {status}")
    elif status == 'MANUAL_REVIEW':
        st.warning(f"⚠️ Routed to: {status}")
    else:
        st.error(f" Status: {status}")
    
    # Details
    with st.expander("📋 Execution Details"):
        st.write("**Action Type:**", result.get('action_type', 'N/A'))
        st.write("**Payment ID:**", result.get('payment_id', 'N/A'))
        
        pattern_name = result.get('pattern_name', 'N/A')
        confidence = result.get('confidence', 0)
        st.write(f"**Pattern:** {pattern_name} (confidence: {confidence:.0%})")
        
        validation = result.get('validation', {})
        if validation:
            st.write("**Validation:**", " Passed" if validation.get('is_valid') else " Failed")
            if validation.get('message'):
                st.write("  ", validation['message'])
        
        reasoning = result.get('reasoning', '')
        if reasoning:
            st.write("**Reasoning:**")
            st.info(reasoning)


def display_learning_progress(patterns_discovered: int, target: int = 10):
    """Display pattern learning progress."""
    
    progress = min(patterns_discovered / target, 1.0)
    st.progress(progress, text=f"Patterns Discovered: {patterns_discovered}/{target}")


def display_anomaly_results(state: Dict[str, Any]):
    """Display detailed anomaly detection results."""
    
    values = state.get('values', {})
    anomaly_results = values.get('anomaly_detection_results', [])
    high_risk_payments = values.get('high_risk_payments', [])
    
    if not anomaly_results:
        return
    
    st.subheader("🚨 Anomaly Detection Results")
    
    # Show high-risk payments first
    if high_risk_payments:
        st.warning(f"⚠️ **{len(high_risk_payments)} payments flagged for manual review**")
        
        for payment in high_risk_payments:
            with st.expander(f"🔴 {payment.get('payment_id', 'N/A')} - ${payment.get('amount', 0):,.2f}"):
                # Find matching anomaly result
                result = next((r for r in anomaly_results 
                              if r['payment_id'] == payment.get('payment_id')), None)
                
                if result:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        risk_level = result.get('risk_level', 'UNKNOWN')
                        color = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(risk_level, "⚪")
                        st.metric("Risk Level", f"{color} {risk_level}")
                    
                    with col2:
                        score = result.get('anomaly_score', 0)
                        st.metric("Anomaly Score", f"{score:.2f}")
                    
                    with col3:
                        st.metric("Review Required", "YES" if result.get('requires_manual_review') else "NO")
                    
                    st.write("**Reasoning:**")
                    st.info(result.get('reasoning', 'No details available'))
                    
                    # Show anomalies detected
                    anomalies = result.get('anomalies', [])
                    if anomalies:
                        st.write("**Detected Anomalies:**")
                        for anomaly in anomalies:
                            st.write(f"- {anomaly}")
    
    # Show all analyzed payments
    if len(anomaly_results) > len(high_risk_payments):
        st.divider()
        with st.expander(f"✅ {len(anomaly_results) - len(high_risk_payments)} payments passed anomaly checks"):
            for result in anomaly_results:
                if not result.get('requires_manual_review'):
                    st.write(f"✓ **{result['payment_id']}** - Risk: {result.get('risk_level', 'LOW')}, Score: {result.get('anomaly_score', 0):.2f}")

