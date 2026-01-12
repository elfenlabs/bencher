"""Abstract base class for build systems."""

from abc import ABC, abstractmethod
from pathlib import Path


class Builder(ABC):
    """Abstract interface for build systems."""
    
    @abstractmethod
    def build(self, source_dir: Path, build_dir: Path, config: dict, quiet: bool = True) -> None:
        """Build the project.
        
        Args:
            source_dir: Path to source code
            build_dir: Path to build output
            config: Configuration dictionary
            quiet: Suppress build output
        """
        pass
    
    @abstractmethod
    def is_built(self, build_dir: Path, target: str) -> bool:
        """Check if the target is already built.
        
        Args:
            build_dir: Path to build output
            target: Target executable name
            
        Returns:
            True if target exists and is executable
        """
        pass
