"""Anomaly Detector Agent - Proactive fraud and error detection."""

import json
from typing import Dict, List

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage

from ...models.state import GraphState
from ...models.payment import Payment
from ...utils.config import get_config, get_matcher_llm
from ...utils.logger import get_logger
from .tools import (
    get_counterparty_baseline_tool,
    compute_anomaly_score_tool,
    assess_risk_level_tool,
    check_sanctions_tool,
)

logger = get_logger(__name__)


def anomaly_detector_node(state: GraphState) -> Dict:
    """Anomaly Detector node - analyzes payments for anomalies before processing."""
    logger.info("🔍 Anomaly Detector Agent Starting...")
    config = get_config()
    
    # Get payments to analyze
    payments_to_analyze = state.new_payments if state.new_payments else []
    
    if not payments_to_analyze:
        logger.warning("  ⚠️ No payments to analyze")
        return {
            "next_node": "END",
        }
    
    logger.info(f"  Analyzing {len(payments_to_analyze)} payment(s)...")
    
    # Create ReAct agent with tools (using system prompt from config)
    llm = get_matcher_llm()
    tools = [
        check_sanctions_tool,
        get_counterparty_baseline_tool,
        compute_anomaly_score_tool,
        assess_risk_level_tool,
    ]
    
    # Get system prompt from config and create agent
    system_prompt = config.agent_prompts.anomaly_detector
    agent = create_react_agent(llm, tools)
    
    # Process each payment
    anomaly_results = []
    high_risk_payments = []
    safe_payments = []
    
    for payment in payments_to_analyze:
        logger.info(f"\n  🔍 Payment {payment.payment_id}...")
        
        # Prepare agent input with system prompt
        agent_input = {
            "messages": [
                SystemMessage(content=system_prompt),
                {
                    "role": "user",
                    "content": f"""Analyze this payment for anomalies and risk.

Payment Details:
- ID: {payment.payment_id}
- Amount: ${payment.amount:,.2f} {payment.currency}
- Counterparty: {payment.counterparty_name}
- Country: {payment.counterparty_country}
- Source Account: {payment.source_account}
- Time: {payment.timestamp} (Hour: {payment.hour_of_day})
- High Value: {payment.is_high_value}
- New Counterparty: {payment.is_new_counterparty}

Use your tools to:
1. Check if counterparty is sanctioned (CRITICAL)
2. Get baseline statistics
3. Compute anomaly score
4. Assess risk level and make routing decision"""
                }
            ]
        }
        
        # Run agent
        result = agent.invoke(agent_input)
        
        # Extract risk assessment
        risk_assessment = _extract_risk_assessment(result, payment)
        anomaly_results.append(risk_assessment)
        
        # Route based on risk
        if risk_assessment.get("requires_manual_review", False):
            high_risk_payments.append(payment)
            logger.warning(f"    ⚠️  HIGH RISK: {risk_assessment.get('reasoning', '')}")
        else:
            safe_payments.append(payment)
            logger.info(f"    ✓ Low risk (score: {risk_assessment.get('anomaly_score', 0):.2f})")
    
    # Summary
    logger.info(f"\n  {'='*60}")
    logger.info(f"  SUMMARY: {len(safe_payments)} safe, {len(high_risk_payments)} flagged")
    logger.info(f"  {'='*60}")
    
    return {
        "new_payments": safe_payments,
        "high_risk_payments": high_risk_payments,
        "anomaly_detection_results": anomaly_results,
        "anomalies_detected": len([r for r in anomaly_results if r.get("anomaly_score", 0) > 0]),
        "high_risk_flagged": len(high_risk_payments),
        "next_node": "pattern_matcher" if safe_payments else "END",
    }


def _extract_risk_assessment(result: Dict, payment: Payment) -> Dict:
    """Extract risk assessment from agent result."""
    risk = {
        "payment_id": payment.payment_id,
        "anomaly_score": 0.0,
        "risk_level": "LOW",
        "requires_manual_review": False,
        "reasoning": "No anomalies detected",
    }
    
    # Look for tool results in agent messages
    if "messages" in result:
        for msg in result["messages"]:
            # Sanctions check
            if isinstance(msg, dict) and msg.get("name") == "check_sanctions_tool":
                try:
                    content = json.loads(msg["content"]) if isinstance(msg["content"], str) else msg["content"]
                    if content.get("is_sanctioned", False):
                        risk.update({
                            "risk_level": "CRITICAL",
                            "requires_manual_review": True,
                            "reasoning": content.get("message", "Sanctioned entity"),
                            "anomaly_score": 1.0,
                        })
                        return risk  # Immediate return
                except:
                    pass
            
            # Risk assessment
            if isinstance(msg, dict) and msg.get("name") == "assess_risk_level_tool":
                try:
                    content = json.loads(msg["content"]) if isinstance(msg["content"], str) else msg["content"]
                    risk.update({
                        "risk_level": content.get("risk_level", "LOW"),
                        "requires_manual_review": content.get("requires_manual_review", False),
                        "reasoning": content.get("reasoning", ""),
                        "anomaly_score": content.get("anomaly_score", 0.0),
                    })
                except:
                    pass
    
    # Fallback: directly call tools if agent didn't use them
    if risk["anomaly_score"] == 0.0:
        logger.info("    Fallback: calling tools directly...")
        
        # Check sanctions
        sanction_result = check_sanctions_tool.invoke({"counterparty_name": payment.counterparty_name})
        if sanction_result.get("is_sanctioned", False):
            risk.update({
                "risk_level": "CRITICAL",
                "requires_manual_review": True,
                "reasoning": sanction_result.get("message", "Sanctioned"),
                "anomaly_score": 1.0,
            })
            return risk
        
        # Get baseline & compute anomaly
        baseline = get_counterparty_baseline_tool.invoke({"counterparty_name": payment.counterparty_name})
        anomaly = compute_anomaly_score_tool.invoke({
            "payment_data": json.dumps(payment.model_dump(), default=str),
            "baseline_data": json.dumps(baseline),
        })
        
        # Assess risk
        risk_result = assess_risk_level_tool.invoke({
            "payment_data": json.dumps(payment.model_dump(), default=str),
            "anomaly_score": anomaly.get("anomaly_score", 0.0),
            "anomalies": json.dumps(anomaly.get("anomalies_detected", [])),
        })
        
        risk.update({
            "anomaly_score": anomaly.get("anomaly_score", 0.0),
            "risk_level": risk_result.get("risk_level", "LOW"),
            "requires_manual_review": risk_result.get("requires_manual_review", False),
            "reasoning": risk_result.get("reasoning", ""),
        })
    
    return risk
