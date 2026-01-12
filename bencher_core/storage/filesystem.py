"""Filesystem-based result storage."""

from pathlib import Path

from bencher_core.storage.base import Storage


class FileSystemStorage(Storage):
    """Store benchmark results as JSON files on the filesystem."""
    
    def __init__(self, results_dir: Path, worktree_dir: Path):
        """Initialize filesystem storage.
        
        Args:
            results_dir: Directory for benchmark result JSON files
            worktree_dir: Directory for git worktrees
        """
        self.results_dir = results_dir
        self.worktree_dir = worktree_dir
    
    def get_result_path(self, name: str, commit_hash: str) -> Path:
        """Get the path where results should be stored."""
        return self.results_dir / f"{name}_{commit_hash}.json"
    
    def result_exists(self, name: str, commit_hash: str) -> bool:
        """Check if results already exist."""
        return self.get_result_path(name, commit_hash).exists()
    
    def ensure_dirs(self) -> None:
        """Ensure storage directories exist."""
        self.results_dir.mkdir(exist_ok=True)
        self.worktree_dir.mkdir(exist_ok=True)
