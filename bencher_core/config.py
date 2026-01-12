"""Configuration loading for bencher."""

import json
from pathlib import Path
from typing import Any


DEFAULT_CONFIG: dict[str, Any] = {
    'build_system': 'cmake',
    'build_type': 'Release',
    'benchmark_target': None,  # Must be specified
    'cmake_generator': 'Ninja',
    'cmake_flags': ['-DCMAKE_CXX_FLAGS=-O3 -DNDEBUG'],
    'benchmark_args': [],
    'worktree_dir': '.bench-worktrees',
    'results_dir': '.bench-results',
}


def load_config(project_root: Path) -> dict:
    """Load configuration from .bencher.json or use defaults."""
    config_path = project_root / '.bencher.json'
    
    config = DEFAULT_CONFIG.copy()
    
    if config_path.exists():
        with open(config_path) as f:
            user_config = json.load(f)
        config.update(user_config)
    
    return config
