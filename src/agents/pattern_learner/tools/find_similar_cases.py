"""Tool to find similar historical payment cases using graph relationships."""

from typing import Dict, Optional
from langchain_core.tools import tool
from ....utils.neo4j_client import get_neo4j_client


@tool
def find_similar_historical_cases_tool(
    error_code: str,
    country: Optional[str] = None,
    payment_type: Optional[str] = None,
    limit: int = 10
) -> Dict:
    """
    Find similar historical payment cases using graph relationships.
    
    Uses Neo4j graph traversals to find payments with the same error that were
    successfully resolved, optionally filtered by country and payment type.
    
    Args:
        error_code: The error code to search for (e.g., 'ERR_ROUTING', 'ERR_TIMEOUT')
        country: Optional country code to filter by (e.g., 'US', 'UK', 'DE')
        payment_type: Optional payment type to filter by (e.g., 'SWIFT', 'WIRE', 'ACH')
        limit: Maximum number of similar cases to return (default: 10)
    
    Returns:
        Dictionary with similar cases including payment details, actions taken,
        outcomes, and operators who performed the actions.
    """
    client = get_neo4j_client()
    
    # Build dynamic WHERE clauses based on optional filters
    where_clauses = ["a.outcome = 'SUCCESS'"]
    if country:
        where_clauses.append("c.name = $country")
    if payment_type:
        where_clauses.append("pt.type = $payment_type")
    
    where_clause = " AND ".join(where_clauses)
    
    query = f"""
    MATCH (e:ErrorType {{code: $error_code}})<-[:HAS_ERROR]-(p:Payment)
    MATCH (p)-[:TO_COUNTRY]->(c:Country)
    MATCH (p)-[:OF_TYPE]->(pt:PaymentType)
    MATCH (p)-[:RESOLVED_BY]->(a:ManualAction)-[:PERFORMED_BY]->(op:Operator)
    WHERE {where_clause}
    RETURN 
        p.payment_id as payment_id,
        p.amount as amount,
        p.currency as currency,
        c.name as country,
        pt.type as payment_type,
        p.is_high_value as is_high_value,
        p.is_new_counterparty as is_new_counterparty,
        a.action_type as action_taken,
        a.action_details as action_details,
        a.reason as resolution_reason,
        a.time_spent_minutes as time_spent,
        op.name as operator
    ORDER BY p.timestamp DESC
    LIMIT $limit
    """
    
    parameters = {
        "error_code": error_code,
        "limit": limit
    }
    if country:
        parameters["country"] = country
    if payment_type:
        parameters["payment_type"] = payment_type
    
    results = client.execute_read_query(query, parameters)
    
    if not results or (len(results) == 1 and "error" in results[0]):
        return {
            "cases_found": 0,
            "cases": [],
            "error": results[0].get("error", "No similar cases found") if results else "No similar cases found",
            "search_criteria": {
                "error_code": error_code,
                "country": country,
                "payment_type": payment_type
            }
        }
    
    return {
        "cases_found": len(results),
        "cases": results,
        "search_criteria": {
            "error_code": error_code,
            "country": country,
            "payment_type": payment_type
        },
        "summary": f"Found {len(results)} similar successful resolutions"
    }

