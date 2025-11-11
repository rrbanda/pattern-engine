"""Tool to compute anomaly score for a payment."""

import json
from typing import Dict
from langchain_core.tools import tool


@tool
def compute_anomaly_score_tool(
    payment_data: str,
    baseline_data: str
) -> Dict:
    """
    Compute anomaly score for a payment based on baseline statistics.
    
    Calculates Z-score and identifies specific anomalies (amount, timing, geography).
    
    Args:
        payment_data: JSON string with payment details (amount, hour_of_day, country, etc.)
        baseline_data: JSON string with baseline statistics (avg_amount, std_amount, etc.)
    
    Returns:
        Dictionary with anomaly score (0.0-1.0), Z-score, and list of detected anomalies.
    """
    # Parse inputs
    payment = json.loads(payment_data) if isinstance(payment_data, str) else payment_data
    baseline = json.loads(baseline_data) if isinstance(baseline_data, str) else baseline_data
    
    anomalies = []
    score = 0.0
    z_score = None
    
    # Check if baseline exists
    if not baseline.get("found", False):
        # New counterparty - automatically flag
        anomalies.append("NEW_COUNTERPARTY: No historical baseline available")
        score += 0.4
    else:
        # 1. Amount Anomaly (Z-Score)
        avg_amount = baseline.get("avg_amount", 0)
        std_amount = baseline.get("std_amount", 0)
        payment_amount = payment.get("amount", 0)
        
        if std_amount > 0 and avg_amount > 0:
            z_score = (payment_amount - avg_amount) / std_amount
            
            if abs(z_score) > 3:
                anomalies.append(f"AMOUNT_OUTLIER: {abs(z_score):.1f} standard deviations from average")
                score += 0.5
            elif abs(z_score) > 2:
                anomalies.append(f"AMOUNT_UNUSUAL: {abs(z_score):.1f} standard deviations from average")
                score += 0.3
        elif payment_amount > avg_amount * 3:
            # Fallback if no std_amount
            anomalies.append(f"AMOUNT_HIGH: 3x average amount (${payment_amount:,.2f} vs ${avg_amount:,.2f})")
            score += 0.4
    
    # 2. High Value Flag
    if payment.get("is_high_value", False):
        anomalies.append("HIGH_VALUE: Transaction exceeds $50K threshold")
        score += 0.2
    
    # 3. Temporal Anomaly (unusual hours)
    hour = payment.get("hour_of_day", 12)
    if hour in [0, 1, 2, 3, 23]:  # Late night/early morning
        anomalies.append(f"UNUSUAL_TIME: Payment at {hour}:00 (outside business hours)")
        score += 0.2
    
    # 4. New Counterparty Flag
    if payment.get("is_new_counterparty", False):
        anomalies.append("NEW_COUNTERPARTY: First transaction with this counterparty")
        score += 0.3
    
    # Cap score at 1.0
    score = min(score, 1.0)
    
    return {
        "anomaly_score": round(score, 3),
        "z_score": round(z_score, 2) if z_score else None,
        "anomalies_detected": anomalies,
        "anomaly_count": len(anomalies),
        "severity": "HIGH" if score >= 0.7 else "MEDIUM" if score >= 0.4 else "LOW",
        "baseline_avg": baseline.get("avg_amount", 0),
        "payment_amount": payment.get("amount", 0)
    }

