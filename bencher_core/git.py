"""Git operations for bencher."""

import subprocess
import sys
from pathlib import Path
from typing import Optional

from bencher_core.formatters.terminal import Colors


def run_cmd(cmd: list[str], cwd: Optional[Path] = None, capture: bool = True, 
            check: bool = True, quiet: bool = False) -> subprocess.CompletedProcess:
    """Run a command and return the result."""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=capture,
            text=True,
            check=check,
        )
        return result
    except subprocess.CalledProcessError as e:
        if not quiet:
            print(f"{Colors.RED}Command failed: {' '.join(cmd)}{Colors.NC}", file=sys.stderr)
            if e.stdout:
                print(e.stdout, file=sys.stderr)
            if e.stderr:
                print(e.stderr, file=sys.stderr)
        raise


def find_project_root(start_path: Path) -> Optional[Path]:
    """Find the git repository root from the starting path."""
    current = start_path.resolve()
    while current != current.parent:
        if (current / '.git').exists():
            return current
        current = current.parent
    return None


def resolve_ref(project_root: Path, ref: str) -> str:
    """Resolve a git ref to a short hash, or return CURRENT for working directory."""
    if ref.upper() == 'CURRENT':
        return 'CURRENT'
    
    try:
        result = run_cmd(['git', 'rev-parse', '--short', ref], cwd=project_root, quiet=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        print(f"{Colors.RED}Error: Cannot resolve ref '{ref}'{Colors.NC}", file=sys.stderr)
        sys.exit(1)


def setup_worktree(project_root: Path, worktree_path: Path, commit_hash: str):
    """Set up a git worktree for the given commit."""
    # Remove existing worktree if present
    try:
        run_cmd(['git', 'worktree', 'remove', '--force', str(worktree_path)], 
                cwd=project_root, quiet=True, check=False)
    except:
        pass
    
    # Create new worktree
    run_cmd(['git', 'worktree', 'add', str(worktree_path), commit_hash, '--quiet'],
            cwd=project_root)


def get_last_n_commits(project_root: Path, n: int) -> list[tuple[str, str]]:
    """Get the last N commit hashes and their short messages.
    
    Returns a list of (short_hash, subject) tuples, ordered oldest to newest.
    """
    try:
        result = run_cmd(
            ['git', 'log', f'-{n}', '--format=%h|%s', '--reverse'],
            cwd=project_root, quiet=True
        )
        commits = []
        for line in result.stdout.strip().split('\n'):
            if '|' in line:
                hash_part, subject = line.split('|', 1)
                # Truncate long subjects
                if len(subject) > 40:
                    subject = subject[:37] + '...'
                commits.append((hash_part.strip(), subject.strip()))
        return commits
    except subprocess.CalledProcessError:
        print(f"{Colors.RED}Error: Failed to get git log{Colors.NC}", file=sys.stderr)
        sys.exit(1)


def get_commit_info(project_root: Path, ref: str) -> tuple[str, str]:
    """Resolve a ref and get its commit info.
    
    Returns (short_hash, subject) tuple. For CURRENT, returns ('CURRENT', 'working directory').
    """
    if ref.upper() == 'CURRENT':
        return ('CURRENT', 'working directory')
    
    try:
        # Get short hash and subject
        result = run_cmd(
            ['git', 'log', '-1', '--format=%h|%s', ref],
            cwd=project_root, quiet=True
        )
        line = result.stdout.strip()
        if '|' in line:
            hash_part, subject = line.split('|', 1)
            if len(subject) > 40:
                subject = subject[:37] + '...'
            return (hash_part.strip(), subject.strip())
        return (ref[:7], ref)
    except subprocess.CalledProcessError:
        print(f"{Colors.RED}Error: Cannot resolve ref '{ref}'{Colors.NC}", file=sys.stderr)
        sys.exit(1)
