"""Tool to get counterparty baseline from Neo4j."""

from typing import Dict, Optional
from langchain_core.tools import tool
from ....utils.neo4j_client import get_neo4j_client


@tool
def get_counterparty_baseline_tool(counterparty_name: str) -> Dict:
    """
    Get behavioral baseline for a counterparty from Neo4j.
    
    Retrieves historical payment statistics to compare against new payments.
    
    Args:
        counterparty_name: Name of the counterparty (e.g., "Company-30")
    
    Returns:
        Dictionary with baseline statistics including average amount, std deviation,
        payment count, and historical payment range.
    """
    client = get_neo4j_client()
    
    query = """
    MATCH (cp:Counterparty {name: $counterparty_name})-[:HAS_BASELINE]->(b:Baseline)
    RETURN 
        b.counterparty_name as counterparty_name,
        b.avg_amount as avg_amount,
        b.std_amount as std_amount,
        b.payment_count as payment_count,
        b.first_payment as first_payment,
        b.last_payment as last_payment,
        cp.profile_type as profile_type,
        cp.industry as industry,
        cp.risk_rating as risk_rating
    """
    
    results = client.execute_read_query(query, {"counterparty_name": counterparty_name})
    
    if not results or "error" in results[0]:
        return {
            "found": False,
            "counterparty_name": counterparty_name,
            "message": "No baseline found for this counterparty",
            "is_new_counterparty": True
        }
    
    baseline = results[0]
    
    return {
        "found": True,
        "counterparty_name": counterparty_name,
        "avg_amount": baseline.get("avg_amount", 0),
        "std_amount": baseline.get("std_amount", 0),
        "payment_count": baseline.get("payment_count", 0),
        "profile_type": baseline.get("profile_type", "UNKNOWN"),
        "industry": baseline.get("industry", "UNKNOWN"),
        "risk_rating": baseline.get("risk_rating", "UNKNOWN"),
        "first_payment": str(baseline.get("first_payment", "")),
        "last_payment": str(baseline.get("last_payment", "")),
        "is_new_counterparty": False
    }

