"""Google Benchmark runner implementation."""

import json
from pathlib import Path

from bencher_core.runners.base import Runner
from bencher_core.git import run_cmd


class GoogleBenchmarkRunner(Runner):
    """Google Benchmark runner implementation."""
    
    def run(self, exe_path: Path, output_path: Path, quick: bool = False,
            extra_args: list[str] = None) -> Path:
        """Run Google Benchmark executable and save JSON results."""
        args = [
            str(exe_path),
            '--benchmark_format=json',
            f'--benchmark_out={output_path}',
            '--benchmark_report_aggregates_only=true',
        ]
        
        if quick:
            args.extend(['--benchmark_min_time=0.1s', '--benchmark_repetitions=1'])
        else:
            args.append('--benchmark_repetitions=3')
        
        if extra_args:
            args.extend(extra_args)
        
        run_cmd(args, capture=True)
        return output_path
    
    def load_results(self, path: Path) -> dict[str, dict]:
        """Load benchmark results from a JSON file."""
        with open(path) as f:
            data = json.load(f)
        return {b['name']: b for b in data.get('benchmarks', [])}
