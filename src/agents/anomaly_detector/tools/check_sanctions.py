"""Tool to check if counterparty is sanctioned."""

from typing import Dict
from langchain_core.tools import tool
from ....utils.neo4j_client import get_neo4j_client


@tool
def check_sanctions_tool(counterparty_name: str) -> Dict:
    """
    Check if a counterparty name matches any sanctioned entities.
    
    Queries Neo4j for sanctioned entities and performs fuzzy matching.
    
    Args:
        counterparty_name: Name of the counterparty to check
    
    Returns:
        Dictionary indicating if sanctioned, the matched entity, and sanction details.
    """
    client = get_neo4j_client()
    
    # Query for exact or partial matches
    query = """
    MATCH (se:SanctionedEntity)
    WHERE toLower(se.name) CONTAINS toLower($counterparty_name)
       OR toLower($counterparty_name) CONTAINS toLower(se.name)
    RETURN 
        se.name as entity_name,
        se.country as country,
        se.sanction_type as sanction_type,
        se.risk as risk
    LIMIT 1
    """
    
    results = client.execute_read_query(query, {"counterparty_name": counterparty_name})
    
    if not results or "error" in results[0]:
        return {
            "is_sanctioned": False,
            "counterparty_name": counterparty_name,
            "message": "No sanctions match found",
            "risk_level": "NONE"
        }
    
    match = results[0]
    
    return {
        "is_sanctioned": True,
        "counterparty_name": counterparty_name,
        "sanctioned_entity": match.get("entity_name"),
        "sanction_type": match.get("sanction_type"),
        "country": match.get("country"),
        "risk_level": match.get("risk", "HIGH"),
        "message": f"CRITICAL: Counterparty matches sanctioned entity '{match.get('entity_name')}' ({match.get('sanction_type')})",
        "immediate_action": "BLOCK_PAYMENT"
    }

