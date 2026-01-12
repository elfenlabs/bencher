"""Data models for bencher."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class CommitInfo:
    """Information about a git commit."""
    hash: str
    subject: str


@dataclass
class BenchmarkResult:
    """A single benchmark measurement."""
    name: str
    real_time: float
    cpu_time: float
    time_unit: str
    iterations: int
    
    @classmethod
    def from_dict(cls, data: dict) -> 'BenchmarkResult':
        """Create from Google Benchmark JSON dict."""
        return cls(
            name=data.get('name', ''),
            real_time=data.get('real_time', 0.0),
            cpu_time=data.get('cpu_time', 0.0),
            time_unit=data.get('time_unit', 'ns'),
            iterations=data.get('iterations', 0),
        )
