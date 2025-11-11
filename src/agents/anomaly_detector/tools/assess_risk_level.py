"""Tool to assess overall risk level for a payment."""

import json
from typing import Dict
from langchain_core.tools import tool


@tool
def assess_risk_level_tool(
    payment_data: str,
    anomaly_score: float,
    anomalies: str
) -> Dict:
    """
    Assess overall risk level considering anomaly score and payment context.
    
    Makes automation decision: should this payment be auto-processed or flagged for review?
    
    Args:
        payment_data: JSON string with payment details
        anomaly_score: Computed anomaly score (0.0-1.0)
        anomalies: JSON string with list of detected anomalies
    
    Returns:
        Dictionary with risk level (LOW/MEDIUM/HIGH), automation decision,
        and reasoning for the assessment.
    """
    # Parse inputs
    payment = json.loads(payment_data) if isinstance(payment_data, str) else payment_data
    anomaly_list = json.loads(anomalies) if isinstance(anomalies, str) else anomalies
    
    # Start with anomaly score
    risk_factors = []
    automation_allowed = True
    risk_level = "LOW"
    
    # Evaluate risk factors
    if anomaly_score >= 0.7:
        risk_level = "HIGH"
        automation_allowed = False
        risk_factors.append(f"High anomaly score: {anomaly_score:.2f}")
    elif anomaly_score >= 0.4:
        risk_level = "MEDIUM"
        risk_factors.append(f"Moderate anomaly score: {anomaly_score:.2f}")
    
    # High-value transactions need extra scrutiny
    if payment.get("is_high_value", False) and anomaly_score >= 0.3:
        risk_level = "HIGH"
        automation_allowed = False
        risk_factors.append("High-value transaction with anomalies")
    
    # New counterparty + high amount = high risk
    if payment.get("is_new_counterparty", False) and payment.get("amount", 0) > 50000:
        risk_level = "HIGH"
        automation_allowed = False
        risk_factors.append("New counterparty with large transaction")
    
    # Multiple anomalies = higher risk
    if len(anomaly_list) >= 3:
        if risk_level != "HIGH":
            risk_level = "MEDIUM"
        risk_factors.append(f"Multiple anomalies detected ({len(anomaly_list)})")
    
    # MEDIUM risk with low confidence = require review
    if risk_level == "MEDIUM" and anomaly_score >= 0.5:
        automation_allowed = False
        risk_factors.append("Medium risk but anomaly score too high for automation")
    
    # Generate reasoning
    if automation_allowed:
        reasoning = f"Risk level: {risk_level}. Payment appears normal with anomaly score {anomaly_score:.2f}. Safe to process."
    else:
        reasoning = f"Risk level: {risk_level}. Manual review required. Factors: {'; '.join(risk_factors)}"
    
    return {
        "risk_level": risk_level,
        "automation_allowed": automation_allowed,
        "requires_manual_review": not automation_allowed,
        "risk_factors": risk_factors,
        "reasoning": reasoning,
        "anomaly_score": anomaly_score,
        "anomaly_count": len(anomaly_list)
    }

