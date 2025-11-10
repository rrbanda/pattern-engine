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
from src.utils.data_loader import DataLoader
from src.utils.logger import setup_logging

console = Console()


def main():
    """Generate synthetic test data."""
    parser = argparse.ArgumentParser(
        description="Generate synthetic test data for pattern engine"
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
    
    args = parser.parse_args()
    
    # Load environment and config
    load_dotenv()
    setup_logging()
    config = get_config()
    
    console.print("\n[bold cyan]Generating Synthetic Test Data[/bold cyan]\n")
    
    # Generate historical data
    console.print("📊 Generating historical payments and manual actions...")
    payments, actions = DataGenerator.generate_historical_data(
        num_payments=args.historical,
        error_rate=args.error_rate,
        success_rate=args.success_rate,
    )
    
    # Save historical data
    DataLoader.save_payments_to_csv(payments, config.storage.historical_payments_path)
    DataLoader.save_actions_to_csv(actions, config.storage.manual_actions_path)
    
    console.print(f"  ✓ Generated {len(payments)} historical payments")
    console.print(f"  ✓ Generated {len(actions)} manual actions")
    console.print(f"  ✓ Saved to {config.storage.historical_payments_path}")
    console.print(f"  ✓ Saved to {config.storage.manual_actions_path}")
    
    # Generate new payments
    console.print("\n📊 Generating new payments to process...")
    new_payments = DataGenerator.generate_new_payments(
        num_payments=args.new,
        error_rate=args.error_rate,
    )
    
    # Save new payments
    DataLoader.save_payments_to_csv(new_payments, config.storage.new_payments_path)
    
    console.print(f"  ✓ Generated {len(new_payments)} new payments")
    console.print(f"  ✓ Saved to {config.storage.new_payments_path}")
    
    # Summary
    console.print("\n[bold green]✓ Test Data Generation Complete![/bold green]\n")
    console.print("[cyan]Next steps:[/cyan]")
    console.print("  1. Run learning: [bold]python main.py learn[/bold]")
    console.print("  2. Process payments: [bold]python main.py process[/bold]")
    console.print("  3. Or use LangGraph Dev: [bold]langgraph dev[/bold]\n")


if __name__ == "__main__":
    main()

