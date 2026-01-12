"""Abstract base class for result storage."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional


class Storage(ABC):
    """Abstract interface for result storage."""
    
    @abstractmethod
    def get_result_path(self, name: str, commit_hash: str) -> Path:
        """Get the path where results should be stored.
        
        Args:
            name: Name identifier for the benchmark run
            commit_hash: Git commit hash
            
        Returns:
            Path for the results file
        """
        pass
    
    @abstractmethod
    def result_exists(self, name: str, commit_hash: str) -> bool:
        """Check if results already exist.
        
        Args:
            name: Name identifier for the benchmark run
            commit_hash: Git commit hash
            
        Returns:
            True if results exist
        """
        pass
    
    @abstractmethod
    def ensure_dirs(self) -> None:
        """Ensure storage directories exist."""
        pass
