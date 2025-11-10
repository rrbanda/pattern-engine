"""Neo4j-based pattern storage - Pure Graph Native."""

import json
from datetime import datetime
from typing import List, Optional

from ..models.pattern import PatternCondition, PaymentPattern
from ..utils.logger import get_logger
from ..utils.neo4j_client import get_neo4j_client

logger = get_logger(__name__)


class Neo4jPatternStore:
    """Store and retrieve payment patterns in Neo4j graph database."""
    
    def __init__(self):
        """Initialize Neo4j pattern store."""
        self.client = get_neo4j_client()
    
    def save_patterns(self, patterns: List[PaymentPattern]) -> bool:
        """
        Save patterns to Neo4j as (:Pattern) nodes with relationships.
        
        Creates:
        - (:Pattern) nodes with pattern attributes
        - (Pattern)-[:LEARNED_FROM]->(Payment) relationships to example payments
        - (Pattern)-[:MATCHES_ERROR]->(ErrorType) relationships
        
        Args:
            patterns: List of PaymentPattern objects to save
            
        Returns:
            True if successful, False otherwise
        """
        if not patterns:
            logger.warning("No patterns to save")
            return False
        
        try:
            for pattern in patterns:
                # Create Pattern node
                create_pattern_query = """
                MERGE (p:Pattern {pattern_id: $pattern_id})
                SET p.pattern_name = $pattern_name,
                    p.description = $description,
                    p.recommended_action = $recommended_action,
                    p.confidence_score = $confidence_score,
                    p.support_count = $support_count,
                    p.success_rate = $success_rate,
                    p.reasoning = $reasoning,
                    p.created_at = datetime($created_at),
                    p.conditions_json = $conditions_json,
                    p.action_details_json = $action_details_json
                RETURN p.pattern_id as id
                """
                
                result = self.client.execute_write_query(create_pattern_query, {
                    "pattern_id": pattern.pattern_id,
                    "pattern_name": pattern.pattern_name,
                    "description": pattern.description,
                    "recommended_action": pattern.recommended_action,
                    "confidence_score": pattern.confidence_score,
                    "support_count": pattern.support_count,
                    "success_rate": pattern.success_rate,
                    "reasoning": pattern.reasoning,
                    "created_at": pattern.created_at.isoformat(),
                    "conditions_json": json.dumps([c.model_dump() for c in pattern.conditions]),
                    "action_details_json": json.dumps(pattern.action_details),
                })
                
                if result and "error" not in result[0]:
                    logger.info(f"  ✓ Saved pattern {pattern.pattern_id} to Neo4j")
                
                # Create relationships to example payments (LEARNED_FROM)
                if pattern.example_payment_ids:
                    link_payments_query = """
                    MATCH (pat:Pattern {pattern_id: $pattern_id})
                    UNWIND $payment_ids as payment_id
                    MATCH (p:Payment {payment_id: payment_id})
                    MERGE (pat)-[:LEARNED_FROM]->(p)
                    """
                    self.client.execute_write_query(link_payments_query, {
                        "pattern_id": pattern.pattern_id,
                        "payment_ids": pattern.example_payment_ids
                    })
                
                # Create relationship to error type (MATCHES_ERROR)
                # Extract error_code from conditions
                error_codes = [
                    c.value for c in pattern.conditions 
                    if c.field == "error_code" and c.operator == "equals"
                ]
                
                if error_codes:
                    link_error_query = """
                    MATCH (pat:Pattern {pattern_id: $pattern_id})
                    MATCH (e:ErrorType {code: $error_code})
                    MERGE (pat)-[:MATCHES_ERROR]->(e)
                    """
                    for error_code in error_codes:
                        self.client.execute_write_query(link_error_query, {
                            "pattern_id": pattern.pattern_id,
                            "error_code": error_code
                        })
            
            logger.info(f"✓ Saved {len(patterns)} patterns to Neo4j graph")
            return True
            
        except Exception as e:
            logger.error(f"Error saving patterns to Neo4j: {e}")
            return False
    
    def load_patterns(self) -> List[PaymentPattern]:
        """
        Load all patterns from Neo4j graph database.
        
        Returns:
            List of PaymentPattern objects
        """
        try:
            query = """
            MATCH (p:Pattern)
            OPTIONAL MATCH (p)-[:LEARNED_FROM]->(payment:Payment)
            WITH p, collect(DISTINCT payment.payment_id) as example_payments
            RETURN 
                p.pattern_id as pattern_id,
                p.pattern_name as pattern_name,
                p.description as description,
                p.recommended_action as recommended_action,
                p.confidence_score as confidence_score,
                p.support_count as support_count,
                p.success_rate as success_rate,
                p.reasoning as reasoning,
                p.created_at as created_at,
                p.conditions_json as conditions_json,
                p.action_details_json as action_details_json,
                example_payments
            ORDER BY p.created_at DESC
            """
            
            results = self.client.execute_read_query(query)
            
            if not results or "error" in results[0]:
                logger.warning("No patterns found in Neo4j")
                return []
            
            patterns = []
            for row in results:
                # Parse conditions from JSON
                conditions_data = json.loads(row["conditions_json"]) if row.get("conditions_json") else []
                conditions = [PatternCondition(**c) for c in conditions_data]
                
                # Parse action details from JSON
                action_details = json.loads(row["action_details_json"]) if row.get("action_details_json") else {}
                
                # Parse created_at (handle Neo4j datetime objects)
                created_at_raw = row.get("created_at")
                if created_at_raw is None:
                    created_at = datetime.now()
                elif isinstance(created_at_raw, str):
                    created_at = datetime.fromisoformat(created_at_raw.replace('Z', '+00:00'))
                elif hasattr(created_at_raw, 'to_native'):
                    # Neo4j datetime object - convert to Python datetime
                    created_at = created_at_raw.to_native()
                else:
                    # Already a datetime object
                    created_at = created_at_raw
                
                pattern = PaymentPattern(
                    pattern_id=row["pattern_id"],
                    pattern_name=row["pattern_name"],
                    description=row["description"],
                    conditions=conditions,
                    recommended_action=row["recommended_action"],
                    action_details=action_details,
                    confidence_score=row["confidence_score"],
                    support_count=row["support_count"],
                    success_rate=row["success_rate"],
                    example_payment_ids=row.get("example_payments", []),
                    reasoning=row["reasoning"],
                    created_at=created_at,
                )
                patterns.append(pattern)
            
            logger.info(f"✓ Loaded {len(patterns)} patterns from Neo4j")
            return patterns
            
        except Exception as e:
            logger.error(f"Error loading patterns from Neo4j: {e}")
            return []
    
    def pattern_exists(self) -> bool:
        """
        Check if any patterns exist in Neo4j.
        
        Returns:
            True if patterns exist, False otherwise
        """
        try:
            query = "MATCH (p:Pattern) RETURN count(p) as count"
            result = self.client.execute_read_query(query)
            
            if result and "error" not in result[0]:
                count = result[0].get("count", 0)
                return count > 0
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking if patterns exist: {e}")
            return False
    
    def clear_patterns(self) -> bool:
        """
        Clear all patterns from Neo4j (for testing/reset).
        
        Returns:
            True if successful, False otherwise
        """
        try:
            query = "MATCH (p:Pattern) DETACH DELETE p"
            self.client.execute_write_query(query)
            logger.info("✓ Cleared all patterns from Neo4j")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing patterns: {e}")
            return False
    
    def get_pattern_by_id(self, pattern_id: str) -> Optional[PaymentPattern]:
        """
        Get a specific pattern by ID from Neo4j.
        
        Args:
            pattern_id: Pattern ID to retrieve
            
        Returns:
            PaymentPattern object or None if not found
        """
        patterns = self.load_patterns()
        for pattern in patterns:
            if pattern.pattern_id == pattern_id:
                return pattern
        return None

