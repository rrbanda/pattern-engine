"""Tool to analyze operator expertise patterns from the payment graph."""

from typing import Dict, Optional
from langchain_core.tools import tool
from ....utils.neo4j_client import get_neo4j_client


@tool
def analyze_operator_expertise_tool(
    error_code: Optional[str] = None,
    action_type: Optional[str] = None
) -> Dict:
    """
    Analyze operator expertise for resolving payment errors.
    
    Uses graph relationships to identify which operators are most successful
    at resolving specific error types or performing specific actions.
    
    Args:
        error_code: Optional error code to filter by (e.g., 'ERR_ROUTING')
        action_type: Optional action type to filter by (e.g., 'REPAIR', 'REROUTE')
    
    Returns:
        Dictionary with operator statistics including success rates, average time,
        and total resolutions.
    """
    client = get_neo4j_client()
    
    # Build dynamic MATCH and WHERE clauses based on filters
    if error_code and action_type:
        match_clause = """
        MATCH (op:Operator)<-[:PERFORMED_BY]-(a:ManualAction)<-[:RESOLVED_BY]-(p:Payment)
              -[:HAS_ERROR]->(e:ErrorType {code: $error_code})
        WHERE a.action_type = $action_type
        """
        filter_desc = f"for {error_code} using {action_type}"
    elif error_code:
        match_clause = """
        MATCH (op:Operator)<-[:PERFORMED_BY]-(a:ManualAction)<-[:RESOLVED_BY]-(p:Payment)
              -[:HAS_ERROR]->(e:ErrorType {code: $error_code})
        """
        filter_desc = f"for {error_code}"
    elif action_type:
        match_clause = """
        MATCH (op:Operator)<-[:PERFORMED_BY]-(a:ManualAction)
        WHERE a.action_type = $action_type
        """
        filter_desc = f"using {action_type}"
    else:
        match_clause = """
        MATCH (op:Operator)<-[:PERFORMED_BY]-(a:ManualAction)
        """
        filter_desc = "across all errors and actions"
    
    query = match_clause + """
    WITH op, 
         count(a) as total_actions,
         sum(CASE WHEN a.outcome = 'SUCCESS' THEN 1 ELSE 0 END) as successful_actions,
         avg(a.time_spent_minutes) as avg_time_spent
    WHERE total_actions >= 1
    RETURN 
        op.name as operator,
        total_actions,
        successful_actions,
        round(toFloat(successful_actions) / total_actions, 3) as success_rate,
        round(avg_time_spent, 1) as avg_time_minutes
    ORDER BY success_rate DESC, total_actions DESC
    """
    
    parameters = {}
    if error_code:
        parameters["error_code"] = error_code
    if action_type:
        parameters["action_type"] = action_type
    
    results = client.execute_read_query(query, parameters)
    
    if not results or (len(results) == 1 and "error" in results[0]):
        return {
            "operators_analyzed": 0,
            "operators": [],
            "error": results[0].get("error", "No operator data found") if results else "No operator data found",
            "filter": filter_desc
        }
    
    return {
        "operators_analyzed": len(results),
        "operators": results,
        "filter": filter_desc,
        "summary": f"Analyzed {len(results)} operators {filter_desc}",
        "insights": {
            "top_performer": results[0]["operator"] if results else None,
            "top_success_rate": results[0]["success_rate"] if results else 0
        }
    }

