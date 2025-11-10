"""Rich console logging utilities."""

import logging
import os
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler
from rich.theme import Theme

# Custom theme for the pattern engine
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "red bold",
    "success": "green",
    "agent": "magenta bold",
    "pattern": "blue",
    "metric": "yellow",
})

console = Console(theme=custom_theme)


def setup_logging(level: Optional[str] = None) -> None:
    """Setup rich console logging.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    if level is None:
        level = os.getenv("LOG_LEVEL", "INFO")
    
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True, markup=True)]
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Configured logger
    """
    return logging.getLogger(name)

