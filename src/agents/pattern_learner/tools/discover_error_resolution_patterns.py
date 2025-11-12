"""Tool to discover error resolution patterns from Neo4j graph."""

from typing import Dict, List
from langchain_core.tools import tool
from ....utils.neo4j_client import get_neo4j_client


@tool
def discover_error_resolution_patterns_tool(min_support: int = 3) -> Dict:
    """
    Discover common error resolution patterns from the payment graph.
    
    This tool uses graph relationships to find which error types are typically
    resolved with which manual actions, based on historical success patterns.
    
    Args:
        min_support: Minimum number of successful cases to consider a pattern valid (default: 3)
    
    Returns:
        Dictionary with discovered patterns including error types, recommended actions,
        support counts, and success rates.
    """
    client = get_neo4j_client()
    
    query = """
    MATCH (e:ErrorType)<-[:HAS_ERROR]-(p:Payment)-[:RESOLVED_BY]->(a:ManualAction)
    WHERE a.outcome = 'SUCCESS'
    WITH e, a.action_type as action_type, 
         count(*) as support_count,
         collect(p.payment_id)[0..5] as example_payments
    WHERE support_count >= $min_support
    RETURN 
        e.error_code as error_code,
        e.description as error_message,
        action_type,
        support_count,
        1.0 as success_rate,
        example_payments
    ORDER BY support_count DESC
    """
    
    results = client.execute_read_query(query, {"min_support": min_support})
    
    if not results or (len(results) == 1 and "error" in results[0]):
        return {
            "patterns_found": 0,
            "patterns": [],
            "error": results[0].get("error", "No patterns found") if results else "No patterns found"
        }
    
    return {
        "patterns_found": len(results),
        "patterns": results,
        "summary": f"Found {len(results)} error resolution patterns with at least {min_support} successful cases"
    }

