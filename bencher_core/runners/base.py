"""Abstract base class for benchmark runners."""

from abc import ABC, abstractmethod
from pathlib import Path


class Runner(ABC):
    """Abstract interface for benchmark runners."""
    
    @abstractmethod
    def run(self, exe_path: Path, output_path: Path, quick: bool = False,
            extra_args: list[str] = None) -> Path:
        """Run benchmarks and return path to results.
        
        Args:
            exe_path: Path to benchmark executable
            output_path: Path to save results
            quick: Run in quick mode (fewer iterations)
            extra_args: Additional arguments to pass
            
        Returns:
            Path to the results file
        """
        pass
    
    @abstractmethod
    def load_results(self, path: Path) -> dict[str, dict]:
        """Load results from output file.
        
        Args:
            path: Path to results file
            
        Returns:
            Dictionary mapping benchmark names to result dicts
        """
        pass
