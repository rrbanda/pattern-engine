"""Generate synthetic test data for the pattern engine.

This script generates:
- Historical payments with errors
- Manual actions taken to resolve them
- New payments to process

Usage:
    python scripts/generate_test_data.py
    python scripts/generate_test_data.py --historical 200 --new 50
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from rich.console import Console

from src.utils.config import get_config
from src.utils.data_generator import DataGenerator
from src.utils.logger import setup_logging
import pandas as pd
from pathlib import Path

console = Console()


def main():
    """Generate synthetic test data."""
    parser = argparse.ArgumentParser(
        description="Generate synthetic test data for pattern engine (anomaly detection enhanced)"
    )
    parser.add_argument(
        "--historical",
        type=int,
        help="Number of historical payments to generate (default: from config)",
    )
    parser.add_argument(
        "--new",
        type=int,
        help="Number of new payments to generate (default: from config)",
    )
    parser.add_argument(
        "--error-rate",
        type=float,
        help="Error rate for payments 0.0-1.0 (default: from config)",
    )
    parser.add_argument(
        "--success-rate",
        type=float,
        help="Success rate for manual actions 0.0-1.0 (default: from config)",
    )
    parser.add_argument(
        "--time-window",
        type=int,
        default=180,
        help="Historical time window in days (default: 180 for 6 months)",
    )
    parser.add_argument(
        "--realistic",
        action="store_true",
        default=True,
        help="Use realistic counterparty behavioral patterns (default: True)",
    )
    parser.add_argument(
        "--preset",
        type=str,
        choices=["minimal", "production", "enterprise"],
        help="Use preset configuration: minimal (300 payments, 3 months), production (600 payments, 6 months), enterprise (1000+ payments, 12 months)",
    )
    
    args = parser.parse_args()
    
    # Load environment and config
    load_dotenv()
    setup_logging()
    config = get_config()
    
    console.print("\n[bold cyan]═══════════════════════════════════════════════════[/bold cyan]")
    console.print("[bold cyan]   Generating Enhanced Test Data (Anomaly Ready)   [/bold cyan]")
    console.print("[bold cyan]═══════════════════════════════════════════════════[/bold cyan]\n")
    
    # Apply preset if specified
    if args.preset:
        if args.preset == "minimal":
            args.historical = 300
            args.time_window = 90  # 3 months
            console.print("[yellow]Preset: MINIMAL - 300 payments, 3 months[/yellow]")
        elif args.preset == "production":
            args.historical = 600
            args.time_window = 180  # 6 months
            console.print("[green]Preset: PRODUCTION - 600 payments, 6 months (RECOMMENDED)[/green]")
        elif args.preset == "enterprise":
            args.historical = 1000
            args.time_window = 365  # 12 months
            console.print("[blue]Preset: ENTERPRISE - 1000 payments, 12 months[/blue]")
    
    console.print(f"\n[cyan]Configuration:[/cyan]")
    console.print(f"  • Historical payments: {args.historical or config.data_generation.num_historical_payments}")
    console.print(f"  • Time window: {args.time_window} days")
    console.print(f"  • Error rate: {args.error_rate or config.data_generation.error_rate:.0%}")
    console.print(f"  • Success rate: {args.success_rate or config.data_generation.success_rate:.0%}")
    console.print(f"  • Realistic patterns: {args.realistic}")
    
    # Generate historical data
    console.print("\n📊 Generating historical payments and manual actions...")
    payments, actions = DataGenerator.generate_historical_data(
        num_payments=args.historical,
        error_rate=args.error_rate,
        success_rate=args.success_rate,
        time_window_days=args.time_window,
        use_realistic_patterns=args.realistic,
    )
    
    # Save historical data
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    historical_path = data_dir / "historical_payments.csv"
    actions_path = data_dir / "manual_actions.csv"
    
    # Save payments to CSV
    payments_df = pd.DataFrame([p.to_dict() for p in payments])
    payments_df.to_csv(historical_path, index=False)
    
    # Save actions to CSV
    actions_df = pd.DataFrame([a.to_dict() for a in actions])
    actions_df.to_csv(actions_path, index=False)
    
    console.print(f"  ✓ Generated {len(payments)} historical payments")
    console.print(f"  ✓ Generated {len(actions)} manual actions")
    console.print(f"  ✓ Saved to {historical_path}")
    console.print(f"  ✓ Saved to {actions_path}")
    
    # Generate new payments
    console.print("\n📊 Generating new payments to process...")
    new_payments = DataGenerator.generate_new_payments(
        num_payments=args.new,
        error_rate=args.error_rate,
    )
    
    # Save new payments
    new_path = data_dir / "new_payments.csv"
    
    new_payments_df = pd.DataFrame([p.to_dict() for p in new_payments])
    new_payments_df.to_csv(new_path, index=False)
    
    console.print(f"  ✓ Generated {len(new_payments)} new payments")
    console.print(f"  ✓ Saved to {new_path}")
    
    # Summary
    console.print("\n[bold green]═══════════════════════════════════════════════════[/bold green]")
    console.print("[bold green]     ✓ Test Data Generation Complete!              [/bold green]")
    console.print("[bold green]═══════════════════════════════════════════════════[/bold green]\n")
    
    console.print("[cyan]📊 Data Summary:[/cyan]")
    console.print(f"  • {len(payments)} historical payments")
    console.print(f"  • {len(actions)} manual actions")
    console.print(f"  • {len(new_payments)} new payments")
    console.print(f"  • Time span: {args.time_window} days")
    
    # Calculate some stats
    failed_payments = sum(1 for p in payments if p.status == "FAILED")
    completed_payments = len(payments) - failed_payments
    console.print(f"\n[cyan]📈 Payment Status:[/cyan]")
    console.print(f"  • Completed: {completed_payments} ({completed_payments/len(payments):.0%})")
    console.print(f"  • Failed: {failed_payments} ({failed_payments/len(payments):.0%})")
    
    console.print("\n[cyan]🚀 Next steps:[/cyan]")
    console.print("  1. Load into Neo4j: [bold]python scripts/load_data_to_neo4j.py[/bold]")
    console.print("  2. Or use LangGraph Dev: [bold]langgraph dev[/bold]")
    console.print("\n[yellow]💡 Tip: For anomaly detection, use --preset production or higher[/yellow]\n")


if __name__ == "__main__":
    main()

