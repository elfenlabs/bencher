"""Runners package for bencher."""

from bencher_core.runners.base import Runner
from bencher_core.runners.google_benchmark import GoogleBenchmarkRunner

__all__ = ['Runner', 'GoogleBenchmarkRunner']
