"""Tool to get overall graph statistics for pattern analysis."""

from typing import Dict
from langchain_core.tools import tool
from ....utils.neo4j_client import get_neo4j_client


@tool
def get_graph_statistics_tool() -> Dict:
    """
    Get overall statistics about the payment graph database.
    
    Returns counts and insights about payments, errors, actions, and success rates
    to help inform pattern learning decisions.
    
    Returns:
        Dictionary with comprehensive statistics about the payment graph including
        node counts, relationship counts, and key metrics.
    """
    client = get_neo4j_client()
    
    # Query for overall statistics
    stats_query = """
    MATCH (p:Payment)
    WITH count(p) as total_payments
    MATCH (p:Payment)-[:HAS_ERROR]->(e:ErrorType)
    WITH total_payments, count(DISTINCT p) as failed_payments, count(DISTINCT e) as error_types
    MATCH (p:Payment)-[:RESOLVED_BY]->(a:ManualAction)
    WITH total_payments, failed_payments, error_types, 
         count(DISTINCT p) as resolved_payments,
         count(DISTINCT a) as total_actions
    MATCH (a:ManualAction)
    WHERE a.outcome = 'SUCCESS'
    WITH total_payments, failed_payments, error_types, resolved_payments, total_actions,
         count(a) as successful_actions
    MATCH (c:Country)
    WITH total_payments, failed_payments, error_types, resolved_payments, total_actions, 
         successful_actions, count(c) as countries
    MATCH (pt:PaymentType)
    WITH total_payments, failed_payments, error_types, resolved_payments, total_actions, 
         successful_actions, countries, count(pt) as payment_types
    MATCH (op:Operator)
    RETURN 
        total_payments,
        failed_payments,
        error_types,
        resolved_payments,
        total_actions,
        successful_actions,
        round(toFloat(successful_actions) / total_actions, 3) as overall_success_rate,
        countries,
        payment_types,
        count(op) as operators
    """
    
    stats_results = client.execute_read_query(stats_query)
    
    # Query for top error types
    top_errors_query = """
    MATCH (e:ErrorType)<-[:HAS_ERROR]-(p:Payment)
    WITH e, count(p) as error_count
    ORDER BY error_count DESC
    LIMIT 5
    RETURN e.code as error_code, e.message as error_message, error_count
    """
    
    top_errors = client.execute_read_query(top_errors_query)
    
    # Query for top action types
    top_actions_query = """
    MATCH (a:ManualAction)
    WHERE a.outcome = 'SUCCESS'
    WITH a.action_type as action_type, count(*) as count
    ORDER BY count DESC
    LIMIT 5
    RETURN action_type, count
    """
    
    top_actions = client.execute_read_query(top_actions_query)
    
    if not stats_results or "error" in stats_results[0]:
        return {
            "error": stats_results[0].get("error", "Unable to fetch statistics") if stats_results else "Unable to fetch statistics"
        }
    
    stats = stats_results[0] if stats_results else {}
    
    return {
        "overall_statistics": stats,
        "top_errors": top_errors if top_errors and "error" not in top_errors[0] else [],
        "top_successful_actions": top_actions if top_actions and "error" not in top_actions[0] else [],
        "summary": f"Graph contains {stats.get('total_payments', 0)} payments, "
                   f"{stats.get('failed_payments', 0)} failures, "
                   f"{stats.get('resolved_payments', 0)} resolved cases with "
                   f"{stats.get('overall_success_rate', 0):.1%} success rate",
        "insights": {
            "automation_potential": stats.get('resolved_payments', 0),
            "pattern_coverage": f"{stats.get('error_types', 0)} distinct error types",
            "resolution_diversity": f"{stats.get('payment_types', 0)} payment types, {stats.get('countries', 0)} countries"
        }
    }

