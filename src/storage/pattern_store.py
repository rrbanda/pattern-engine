"""JSON-based pattern storage."""

import json
from pathlib import Path
from typing import List, Optional

from ..models.pattern import PaymentPattern


class PatternStore:
    """Manages persistence of learned patterns to JSON."""

    def __init__(self, storage_path: str = None):
        """Initialize pattern store.
        
        Args:
            storage_path: Path to JSON file for storing patterns (uses config if None)
        """
        if storage_path is None:
            from ..utils.config import get_config
            config = get_config()
            storage_path = config.storage.patterns_path
        
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

    def save_patterns(self, patterns: List[PaymentPattern]) -> None:
        """Save patterns to JSON file.
        
        Args:
            patterns: List of patterns to save
        """
        pattern_dicts = [p.to_dict() for p in patterns]
        with open(self.storage_path, "w") as f:
            json.dump(pattern_dicts, f, indent=2, default=str)

    def load_patterns(self) -> List[PaymentPattern]:
        """Load patterns from JSON file.
        
        Returns:
            List of loaded patterns, empty list if file doesn't exist
        """
        if not self.storage_path.exists():
            return []
        
        with open(self.storage_path, "r") as f:
            pattern_dicts = json.load(f)
        
        return [PaymentPattern.from_dict(p) for p in pattern_dicts]

    def get_pattern_by_id(self, pattern_id: str) -> Optional[PaymentPattern]:
        """Get a specific pattern by ID.
        
        Args:
            pattern_id: Pattern identifier
            
        Returns:
            Pattern if found, None otherwise
        """
        patterns = self.load_patterns()
        for pattern in patterns:
            if pattern.pattern_id == pattern_id:
                return pattern
        return None

    def pattern_exists(self) -> bool:
        """Check if any patterns exist.
        
        Returns:
            True if patterns file exists and has patterns
        """
        if not self.storage_path.exists():
            return False
        patterns = self.load_patterns()
        return len(patterns) > 0

    def clear_patterns(self) -> None:
        """Delete all stored patterns."""
        if self.storage_path.exists():
            self.storage_path.unlink()

