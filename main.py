"""CLI for Manual Pattern Engine."""

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from src.graph.workflow import create_workflow
from src.models.state import GraphState
from src.storage.pattern_store import PatternStore
from src.utils.config import get_config
from src.utils.data_loader import DataLoader
from src.utils.logger import setup_logging

console = Console()


def learn_patterns():
    """Learn patterns from historical data."""
    console.print("\n[bold cyan]Learning patterns from historical data...[/bold cyan]")
    
    # Load config
    config = get_config()
    
    # Load historical data
    console.print("📂 Loading historical data...")
    payments = DataLoader.load_payments(config.storage.historical_payments_path)
    actions = DataLoader.load_manual_actions(config.storage.manual_actions_path)
    
    if not payments or not actions:
        console.print("[red]Error: No historical data found. Run 'generate-data' first.[/red]")
        sys.exit(1)
    
    console.print(f"✓ Loaded {len(payments)} payments and {len(actions)} actions")
    
    # Create workflow
    workflow = create_workflow()
    
    # Initialize state for learning mode
    initial_state = GraphState(
        mode="learn",
        historical_payments=payments,
        manual_actions=actions,
    )
    
    # Run workflow (returns dict in LangGraph 1.0)
    console.print("\n🤖 Running pattern learning agent...")
    final_state_dict = workflow.invoke(initial_state.model_dump())
    
    # Extract learned patterns from state dict
    learned_patterns = final_state_dict.get("learned_patterns", [])
    
    # Save learned patterns
    if learned_patterns:
        pattern_store = PatternStore()
        pattern_store.save_patterns(learned_patterns)
        
        console.print(f"\n[green]✓ Discovered {len(learned_patterns)} patterns[/green]")
        
        # Display patterns
        table = Table(title="Learned Patterns")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="magenta")
        table.add_column("Action", style="yellow")
        table.add_column("Support", justify="right", style="green")
        table.add_column("Success Rate", justify="right", style="green")
        table.add_column("Confidence", justify="right", style="green")
        
        for pattern in learned_patterns:
            table.add_row(
                pattern.pattern_id,
                pattern.pattern_name,
                pattern.recommended_action,
                str(pattern.support_count),
                f"{pattern.success_rate:.1%}",
                f"{pattern.confidence_score:.1%}",
            )
        
        console.print(table)
        console.print(f"\n💾 Patterns saved to {config.storage.patterns_path}")
    else:
        console.print("[yellow]⚠ No patterns discovered[/yellow]")


def process_payments():
    """Process new payments using learned patterns."""
    console.print("\n[bold cyan]Processing new payments...[/bold cyan]")
    
    # Load config
    config = get_config()
    
    # Check if patterns exist
    pattern_store = PatternStore()
    if not pattern_store.pattern_exists():
        console.print("[red]Error: No patterns found. Run 'learn' first.[/red]")
        sys.exit(1)
    
    # Load new payments
    console.print("📂 Loading new payments...")
    new_payments = DataLoader.load_payments(config.storage.new_payments_path)
    
    if not new_payments:
        console.print("[red]Error: No new payments found. Run 'generate-data' first.[/red]")
        sys.exit(1)
    
    console.print(f"✓ Loaded {len(new_payments)} new payments")
    
    # Create workflow
    workflow = create_workflow()
    
    # Initialize state for processing mode
    initial_state = GraphState(
        mode="process",
        new_payments=new_payments,
        current_payment=new_payments[0] if new_payments else None,
        current_payment_index=0,
    )
    
    # Run workflow (returns dict in LangGraph 1.0)
    console.print("\n🤖 Running pattern matching and action execution...\n")
    final_state_dict = workflow.invoke(initial_state.model_dump())
    
    # Display results
    console.print("\n[bold green]Processing Complete![/bold green]")
    
    # Metrics table
    metrics_table = Table(title="Metrics")
    metrics_table.add_column("Metric", style="cyan")
    metrics_table.add_column("Value", justify="right", style="yellow")
    
    automation_rate = (
        final_state.automated_actions / final_state.payments_processed * 100
        if final_state.payments_processed > 0 else 0
    )
    
    # Extract metrics from state dict
    payments_processed = final_state_dict.get("payments_processed", 0)
    automated_actions = final_state_dict.get("automated_actions", 0)
    manual_fallbacks = final_state_dict.get("manual_fallbacks", 0)
    
    metrics_table.add_row("Payments Processed", str(payments_processed))
    metrics_table.add_row("Automated Actions", str(automated_actions))
    metrics_table.add_row("Manual Fallbacks", str(manual_fallbacks))
    metrics_table.add_row("Automation Rate", f"{automation_rate:.1f}%")
    
    if final_state.pattern_matches:
        avg_confidence = sum(m.confidence for m in final_state.pattern_matches if m.confidence > 0) / len(
            [m for m in final_state.pattern_matches if m.confidence > 0]
        ) if any(m.confidence > 0 for m in final_state.pattern_matches) else 0
        metrics_table.add_row("Avg Confidence", f"{avg_confidence:.1%}")
    
    console.print(metrics_table)
    
    # Save results
    output_file = Path(config.storage.processed_output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, "w") as f:
        json.dump({
            "metrics": {
                "payments_processed": final_state.payments_processed,
                "automated_actions": final_state.automated_actions,
                "manual_fallbacks": final_state.manual_fallbacks,
                "automation_rate": automation_rate,
            },
            "matches": [m.to_dict() for m in final_state.pattern_matches],
            "executions": final_state.execution_results,
        }, f, indent=2, default=str)
    
    console.print(f"\n💾 Results saved to {output_file}")
    console.print(f"📁 Individual decisions saved to {config.storage.decisions_output_path}/")


def evaluate():
    """Evaluate pattern effectiveness."""
    console.print("\n[bold cyan]Evaluating Patterns...[/bold cyan]")
    
    # Load patterns
    pattern_store = PatternStore()
    patterns = pattern_store.load_patterns()
    
    if not patterns:
        console.print("[red]Error: No patterns found. Run 'learn' first.[/red]")
        sys.exit(1)
    
    # Display patterns with details
    for pattern in patterns:
        console.print(f"\n[bold magenta]{pattern.pattern_name}[/bold magenta]")
        console.print(f"ID: {pattern.pattern_id}")
        console.print(f"Description: {pattern.description}")
        console.print(f"Action: {pattern.recommended_action}")
        console.print(f"Support: {pattern.support_count} cases")
        console.print(f"Success Rate: {pattern.success_rate:.1%}")
        console.print(f"Confidence: {pattern.confidence_score:.1%}")
        console.print(f"\nConditions:")
        for cond in pattern.conditions:
            console.print(f"  • {cond.description}")
        console.print(f"\nReasoning: {pattern.reasoning}")
    
    # Load config
    config = get_config()
    
    # Load processing results if available
    result_file = Path(config.storage.processed_output_path)
    if result_file.exists():
        console.print("\n[bold cyan]Processing Results:[/bold cyan]")
        with open(result_file) as f:
            results = json.load(f)
        
        metrics = results.get("metrics", {})
        console.print(f"Automation Rate: {metrics.get('automation_rate', 0):.1f}%")
        console.print(f"Automated Actions: {metrics.get('automated_actions', 0)}")
        console.print(f"Manual Fallbacks: {metrics.get('manual_fallbacks', 0)}")


def main():
    """Main CLI entry point."""
    load_dotenv()
    setup_logging()
    
    parser = argparse.ArgumentParser(
        description="Manual Pattern Engine - Automated payment processing",
        epilog="Note: Generate test data first using: python scripts/generate_test_data.py"
    )
    parser.add_argument(
        "command",
        choices=["learn", "process", "evaluate"],
        help="Command to execute",
    )
    
    args = parser.parse_args()
    
    if args.command == "learn":
        learn_patterns()
    elif args.command == "process":
        process_payments()
    elif args.command == "evaluate":
        evaluate()


if __name__ == "__main__":
    main()

