#!/usr/bin/env python3
"""Load CSV data into Neo4j via MCP Server.

Since direct Bolt connection is not accessible externally,
we use the MCP Neo4j Cypher server to execute write queries.
"""

import json
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import pandas as pd
import requests
from rich.console import Console
from rich.progress import track

from src.models.payment import ManualAction, Payment
from src.utils.config import get_config

console = Console()

# MCP Server endpoint
MCP_URL = "https://mcp-payments-business-rules-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/mcp/"


def call_mcp_tool(tool_name: str, arguments: dict) -> dict:
    """Call an MCP tool via HTTP/SSE."""
    headers = {
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json"
    }
    
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    
    try:
        response = requests.post(MCP_URL, json=payload, headers=headers, verify=False, timeout=30)
        
        # Parse SSE response
        for line in response.iter_lines(decode_unicode=True):
            if line and line.startswith('data: '):
                data = json.loads(line[6:])
                if 'result' in data:
                    return data['result']
                elif 'error' in data:
                    raise Exception(f"MCP Error: {data['error']}")
        
        raise Exception("No result from MCP server")
    
    except Exception as e:
        console.print(f"[red]✗ MCP call failed: {e}[/red]")
        raise


def test_mcp_connection():
    """Test if MCP server is accessible."""
    console.print("\n[cyan]🔌 Testing MCP connection...[/cyan]")
    
    try:
        result = call_mcp_tool("get_neo4j_schema", {"sample_size": 10})
        console.print("[green]✓ MCP server is accessible[/green]")
        return True
    except Exception as e:
        console.print(f"[red]✗ Cannot connect to MCP server: {e}[/red]")
        return False


def clear_database():
    """Clear all nodes and relationships."""
    console.print("\n[yellow]⚠️  Clearing existing data...[/yellow]")
    
    # Note: MCP server is read-only, so we can't clear data via MCP
    console.print("[yellow]⚠️  MCP server is READ-ONLY - cannot clear data[/yellow]")
    console.print("[yellow]   You'll need to clear manually or request write access[/yellow]")


def load_payments_via_mcp(payments: list[Payment]):
    """Load payments into Neo4j via MCP."""
    console.print(f"\n[cyan]💳 Loading {len(payments)} payments via MCP...[/cyan]")
    
    # Since MCP is read-only, we can only query
    console.print("[yellow]⚠️  MCP server is READ-ONLY[/yellow]")
    console.print("[yellow]   Cannot write data via current MCP configuration[/yellow]")
    console.print("\n[cyan]Options:[/cyan]")
    console.print("  1. Deploy with NEO4J_READ_ONLY=false")
    console.print("  2. Use internal bolt connection from within cluster")
    console.print("  3. Create a write-enabled MCP server")


def query_existing_data():
    """Query what's already in Neo4j."""
    console.print("\n[cyan]📊 Querying existing Neo4j data...[/cyan]")
    
    try:
        # Get schema
        schema = call_mcp_tool("get_neo4j_schema", {"sample_size": 100})
        console.print("\n[bold]Database Schema:[/bold]")
        console.print(json.dumps(schema, indent=2)[:500] + "...")
        
        # Count nodes
        result = call_mcp_tool("read_neo4j_cypher", {
            "query": "MATCH (n) RETURN labels(n) as label, count(*) as count ORDER BY count DESC"
        })
        
        console.print("\n[bold]Node Counts:[/bold]")
        if result.get('content'):
            for item in json.loads(result['content'][0]['text']):
                console.print(f"  • {item['label']}: {item['count']}")
        
    except Exception as e:
        console.print(f"[yellow]Database appears to be empty: {e}[/yellow]")


def main():
    """Main function."""
    console.print("\n[bold cyan]═══════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]    Test Neo4j MCP Server Connection           [/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════════════════[/bold cyan]")
    
    # Test connection
    if not test_mcp_connection():
        console.print("\n[red]✗ Cannot proceed without MCP connection[/red]")
        return 1
    
    # Query existing data
    query_existing_data()
    
    # Load config
    config = get_config()
    
    # Load CSV data
    console.print("\n[cyan]📂 Loading CSV data...[/cyan]")
    historical_payments_df = pd.read_csv(config.storage.historical_payments_path)
    console.print(f"[green]✓ Loaded {len(historical_payments_df)} payments from CSV[/green]")
    
    # Attempt to load
    console.print("\n[bold yellow]═══════════════════════════════════════════════════[/bold yellow]")
    console.print("[bold yellow]           MCP SERVER IS READ-ONLY                  [/bold yellow]")
    console.print("[bold yellow]═══════════════════════════════════════════════════[/bold yellow]")
    console.print("\n[cyan]To load data, you need:[/cyan]")
    console.print("  1. Redeploy MCP server with NEO4J_READ_ONLY=false")
    console.print("  2. OR run data loader from WITHIN the OpenShift cluster")
    console.print("  3. OR expose Neo4j Bolt port externally")
    console.print("\n[cyan]Current setup allows:[/cyan]")
    console.print("  ✓ Read queries via MCP")
    console.print("  ✗ Write queries (disabled for safety)")
    
    console.print("\n[bold green]✅ MCP connection test successful![/bold green]")
    console.print("[cyan]Ready to query Neo4j once data is loaded[/cyan]")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

