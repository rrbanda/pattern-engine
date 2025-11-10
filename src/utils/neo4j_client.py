"""Neo4j graph database client for Pattern Engine."""

from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase, RoutingControl
from contextlib import contextmanager

from .config import get_config


class Neo4jClient:
    """Neo4j graph database client."""
    
    def __init__(self):
        """Initialize Neo4j connection from config."""
        config = get_config()
        self.uri = config.neo4j.uri
        self.username = config.neo4j.username
        self.password = config.neo4j.password
        self.database = config.neo4j.database
        self._driver = None
    
    @property
    def driver(self):
        """Lazy-load the Neo4j driver."""
        if self._driver is None:
            self._driver = GraphDatabase.driver(
                self.uri,
                auth=(self.username, self.password)
            )
        return self._driver
    
    def close(self):
        """Close the Neo4j driver connection."""
        if self._driver is not None:
            self._driver.close()
            self._driver = None
    
    def execute_read_query(
        self, 
        query: str, 
        parameters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a read-only Cypher query.
        
        Args:
            query: Cypher query string
            parameters: Query parameters
            
        Returns:
            List of result dictionaries
        """
        if parameters is None:
            parameters = {}
        
        try:
            records, _, _ = self.driver.execute_query(
                query,
                parameters_=parameters,
                database_=self.database,
                routing_=RoutingControl.READ,
            )
            
            # Convert records to list of dicts
            results = []
            for record in records:
                results.append(dict(record))
            
            return results
        
        except Exception as e:
            return [{"error": str(e), "query": query}]
    
    def execute_write_query(
        self,
        query: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a write Cypher query.
        
        Args:
            query: Cypher query string
            parameters: Query parameters
            
        Returns:
            List of result dictionaries
        """
        if parameters is None:
            parameters = {}
        
        try:
            records, _, _ = self.driver.execute_query(
                query,
                parameters_=parameters,
                database_=self.database,
                routing_=RoutingControl.WRITE,
            )
            
            # Convert records to list of dicts
            results = []
            for record in records:
                results.append(dict(record))
            
            return results
        
        except Exception as e:
            return [{"error": str(e), "query": query}]


# Global client instance (lazy-loaded)
_neo4j_client: Optional[Neo4jClient] = None


def get_neo4j_client() -> Neo4jClient:
    """Get or create the global Neo4j client instance."""
    global _neo4j_client
    if _neo4j_client is None:
        _neo4j_client = Neo4jClient()
    return _neo4j_client


def close_neo4j_client():
    """Close the global Neo4j client instance."""
    global _neo4j_client
    if _neo4j_client is not None:
        _neo4j_client.close()
        _neo4j_client = None

