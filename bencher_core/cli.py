"""CLI entrypoint for bencher."""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from bencher_core.config import load_config
from bencher_core.git import (
    find_project_root,
    resolve_ref,
    setup_worktree,
    get_last_n_commits,
    get_commit_info,
    run_cmd,
)
from bencher_core.formatters.terminal import Colors, print_header
from bencher_core.builders.cmake import CMakeBuilder
from bencher_core.runners.google_benchmark import GoogleBenchmarkRunner
from bencher_core.comparison import compare_results, compare_multi_results


def run_for_ref(project_root: Path, config: dict, ref: str, commit_hash: str, 
                name: str, results_dir: Path, worktree_dir: Path, quick: bool) -> Path:
    """Build and run benchmarks for a given ref, return results path."""
    result_file = results_dir / f"{name}_{commit_hash}.json"
    
    builder = CMakeBuilder()
    runner = GoogleBenchmarkRunner()
    
    print(f"{Colors.BOLD}{'━' * 64}{Colors.NC}")
    
    if commit_hash == 'CURRENT':
        # Use dedicated build directory for CURRENT to ensure Release build
        current_path = worktree_dir / 'CURRENT'
        current_path.mkdir(exist_ok=True)
        build_path = current_path / 'build'
        source_path = project_root  # Still use working directory as source
        print(f"{Colors.BLUE}[{name}]{Colors.NC} Building from {Colors.YELLOW}working directory{Colors.NC} (Release)...")
    else:
        # Use worktree
        worktree_path = worktree_dir / commit_hash
        build_path = worktree_path / 'build'
        source_path = worktree_path
        
        # Check if we can reuse cached build
        benchmark_target = config.get('benchmark_target', '')
        
        if builder.is_built(build_path, benchmark_target):
            print(f"{Colors.GREEN}[{name}]{Colors.NC} Reusing cached build for {Colors.YELLOW}{ref} ({commit_hash}){Colors.NC}")
        else:
            print(f"{Colors.BLUE}[{name}]{Colors.NC} Setting up worktree for {Colors.YELLOW}{ref} ({commit_hash}){Colors.NC}")
            setup_worktree(project_root, worktree_path, commit_hash)
            print(f"{Colors.BLUE}[{name}]{Colors.NC} Building...")
            builder.build(source_path, build_path, config)
    
    # Build if needed
    if commit_hash == 'CURRENT':
        builder.build(source_path, build_path, config)
    
    # Find benchmark executable
    benchmark_target = config.get('benchmark_target', '')
    benchmark_exe = build_path / benchmark_target
    
    if not benchmark_exe.exists():
        print(f"{Colors.RED}Error: Benchmark executable not found: {benchmark_exe}{Colors.NC}", file=sys.stderr)
        sys.exit(1)
    
    print(f"{Colors.BLUE}[{name}]{Colors.NC} Running benchmarks...")
    runner.run(benchmark_exe, result_file, quick=quick, extra_args=config.get('benchmark_args'))
    print(f"{Colors.GREEN}[{name}]{Colors.NC} Results saved to {Colors.CYAN}{result_file}{Colors.NC}")
    
    return result_file


def main():
    parser = argparse.ArgumentParser(
        description='Compare Google Benchmark results across git commits',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  bencher                          # Compare HEAD vs working directory (CURRENT)
  bencher --quick                  # Same, but faster (less accurate)
  bencher HEAD~1 HEAD              # Compare two commits
  bencher main feature-branch      # Compare branches
  bencher HEAD~5 CURRENT           # Compare commit vs working directory
  bencher --last 5                 # Compare last 5 commits
  bencher --last 10 --quick        # Compare last 10 commits (quick mode)
  bencher --multi abc123 def456 HEAD  # Compare specific commits

Special refs:
  CURRENT    Use the current working directory (uncommitted changes)

Configuration:
  Create a .bencher.json file in your project root to configure:
  {
    "benchmark_target": "my_benchmarks",
    "cmake_generator": "Ninja",
    "cmake_flags": ["-DCMAKE_CXX_FLAGS=-O3"]
  }
        """
    )
    
    parser.add_argument('baseline', nargs='?', default='HEAD',
                        help='Git ref for baseline (default: HEAD)')
    parser.add_argument('compare', nargs='?', default='CURRENT',
                        help='Git ref to compare (default: CURRENT)')
    parser.add_argument('-q', '--quick', action='store_true',
                        help='Run benchmarks with minimal iterations (faster, less accurate)')
    parser.add_argument('-t', '--target', 
                        help='Benchmark target/executable name (overrides config)')
    parser.add_argument('-C', '--directory', type=Path,
                        help='Run in specified directory (default: current directory)')
    parser.add_argument('--init', action='store_true',
                        help='Create a sample .bencher.json configuration file')
    parser.add_argument('--clean', action='store_true',
                        help='Remove worktree and results directories')
    parser.add_argument('-l', '--last', type=int, metavar='N',
                        help='Compare benchmarks across the last N commits')
    parser.add_argument('-m', '--multi', nargs='+', metavar='REF',
                        help='Compare benchmarks across multiple specified commits')
    parser.add_argument('-f', '--filter', metavar='PATTERN',
                        help='Filter benchmarks by pattern (forwarded to --benchmark_filter)')
    
    args = parser.parse_args()
    
    # Find project root
    start_dir = args.directory or Path.cwd()
    project_root = find_project_root(start_dir)
    
    if not project_root:
        print(f"{Colors.RED}Error: Not in a git repository{Colors.NC}", file=sys.stderr)
        sys.exit(1)
    
    # Handle --init
    if args.init:
        config_path = project_root / '.bencher.json'
        if config_path.exists():
            print(f"{Colors.YELLOW}Config file already exists: {config_path}{Colors.NC}")
            sys.exit(1)
        
        sample_config = {
            "benchmark_target": "benchmarks",
            "build_type": "Release",
            "cmake_generator": "Ninja",
            "cmake_flags": ["-DCMAKE_CXX_FLAGS=-O3 -DNDEBUG"],
            "benchmark_args": []
        }
        with open(config_path, 'w') as f:
            json.dump(sample_config, f, indent=2)
        print(f"{Colors.GREEN}Created config file: {config_path}{Colors.NC}")
        print("Edit this file to configure your benchmark target and build settings.")
        sys.exit(0)
    
    # Handle --clean
    if args.clean:
        config = load_config(project_root)
        worktree_dir = project_root / config['worktree_dir']
        results_dir = project_root / config['results_dir']
        
        cleaned = False
        if worktree_dir.exists():
            # Remove git worktrees properly first
            try:
                result = run_cmd(['git', 'worktree', 'list', '--porcelain'], 
                                cwd=project_root, quiet=True)
                for line in result.stdout.split('\n'):
                    if line.startswith('worktree ') and str(worktree_dir) in line:
                        wt_path = line.replace('worktree ', '')
                        run_cmd(['git', 'worktree', 'remove', '--force', wt_path],
                                cwd=project_root, quiet=True, check=False)
            except:
                pass
            shutil.rmtree(worktree_dir, ignore_errors=True)
            print(f"{Colors.GREEN}Removed:{Colors.NC} {worktree_dir}")
            cleaned = True
        
        if results_dir.exists():
            shutil.rmtree(results_dir, ignore_errors=True)
            print(f"{Colors.GREEN}Removed:{Colors.NC} {results_dir}")
            cleaned = True
        
        if cleaned:
            print(f"{Colors.GREEN}✓ Clean complete!{Colors.NC}")
        else:
            print(f"{Colors.YELLOW}Nothing to clean.{Colors.NC}")
        sys.exit(0)
    
    # Load config
    config = load_config(project_root)
    
    # Override with CLI args
    if args.target:
        config['benchmark_target'] = args.target
    
    if args.filter:
        # Append benchmark_filter to benchmark_args
        benchmark_args = config.get('benchmark_args', [])
        benchmark_args.append(f'--benchmark_filter={args.filter}')
        config['benchmark_args'] = benchmark_args
    
    # Validate config
    if not config.get('benchmark_target'):
        print(f"{Colors.RED}Error: No benchmark target specified.{Colors.NC}", file=sys.stderr)
        print(f"Either create a .bencher.json with 'benchmark_target', or use --target", file=sys.stderr)
        sys.exit(1)
    
    # Set up directories
    worktree_dir = project_root / config['worktree_dir']
    results_dir = project_root / config['results_dir']
    worktree_dir.mkdir(exist_ok=True)
    results_dir.mkdir(exist_ok=True)
    
    # Handle --last mode (multi-commit comparison)
    if args.last:
        if args.last < 2:
            print(f"{Colors.RED}Error: --last requires at least 2 commits{Colors.NC}", file=sys.stderr)
            sys.exit(1)
        
        print_header()
        commits = get_last_n_commits(project_root, args.last)
        
        if len(commits) < 2:
            print(f"{Colors.RED}Error: Not enough commits in history (found {len(commits)}){Colors.NC}", file=sys.stderr)
            sys.exit(1)
        
        print(f"{Colors.BOLD}Comparing last {len(commits)} commits:{Colors.NC}")
        for commit_hash, subject in commits:
            print(f"  {Colors.YELLOW}{commit_hash}{Colors.NC}: {subject}")
        print()
        
        # Run benchmarks for each commit
        result_paths = []
        for i, (commit_hash, subject) in enumerate(commits, 1):
            print(f"\n{Colors.BOLD}Phase {i}/{len(commits)}: Benchmarking {commit_hash}{Colors.NC}")
            result_path = run_for_ref(
                project_root, config, commit_hash, commit_hash,
                f'commit_{i}', results_dir, worktree_dir, args.quick
            )
            result_paths.append((commit_hash, subject, result_path))
        
        # Compare all results
        print(f"\n{Colors.BOLD}Comparing results across {len(commits)} commits{Colors.NC}")
        compare_multi_results(result_paths)
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}✓ Multi-commit comparison complete!{Colors.NC}")
        print(f"Results saved in: {Colors.CYAN}{results_dir}{Colors.NC}")
    elif args.multi:
        # Multi-commit comparison with manually specified refs
        if len(args.multi) < 2:
            print(f"{Colors.RED}Error: --multi requires at least 2 commits{Colors.NC}", file=sys.stderr)
            sys.exit(1)
        
        print_header()
        
        # Resolve all refs and get their info
        commits = [get_commit_info(project_root, ref) for ref in args.multi]
        
        print(f"{Colors.BOLD}Comparing {len(commits)} commits:{Colors.NC}")
        for commit_hash, subject in commits:
            print(f"  {Colors.YELLOW}{commit_hash}{Colors.NC}: {subject}")
        print()
        
        # Run benchmarks for each commit
        result_paths = []
        for i, (commit_hash, subject) in enumerate(commits, 1):
            print(f"\n{Colors.BOLD}Phase {i}/{len(commits)}: Benchmarking {commit_hash}{Colors.NC}")
            result_path = run_for_ref(
                project_root, config, commit_hash, commit_hash,
                f'commit_{i}', results_dir, worktree_dir, args.quick
            )
            result_paths.append((commit_hash, subject, result_path))
        
        # Compare all results
        print(f"\n{Colors.BOLD}Comparing results across {len(commits)} commits{Colors.NC}")
        compare_multi_results(result_paths)
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}✓ Multi-commit comparison complete!{Colors.NC}")
        print(f"Results saved in: {Colors.CYAN}{results_dir}{Colors.NC}")
    else:
        # Standard two-commit comparison
        baseline_hash = resolve_ref(project_root, args.baseline)
        compare_hash = resolve_ref(project_root, args.compare)
        
        print_header()
        
        if baseline_hash == 'CURRENT':
            print(f"{Colors.BLUE}Baseline:{Colors.NC} {Colors.YELLOW}CURRENT (working directory){Colors.NC}")
        else:
            print(f"{Colors.BLUE}Baseline:{Colors.NC} {args.baseline} {Colors.YELLOW}({baseline_hash}){Colors.NC}")
        
        if compare_hash == 'CURRENT':
            print(f"{Colors.BLUE}Compare:{Colors.NC}  {Colors.YELLOW}CURRENT (working directory){Colors.NC}")
        else:
            print(f"{Colors.BLUE}Compare:{Colors.NC}  {args.compare} {Colors.YELLOW}({compare_hash}){Colors.NC}")
        print()
        
        # Run benchmarks
        print(f"\n{Colors.BOLD}Phase 1: Running baseline benchmarks{Colors.NC}")
        baseline_result = run_for_ref(
            project_root, config, args.baseline, baseline_hash,
            'baseline', results_dir, worktree_dir, args.quick
        )
        
        print(f"\n{Colors.BOLD}Phase 2: Running comparison benchmarks{Colors.NC}")
        compare_result = run_for_ref(
            project_root, config, args.compare, compare_hash,
            'compare', results_dir, worktree_dir, args.quick
        )
        
        # Compare results
        print(f"\n{Colors.BOLD}Phase 3: Comparing results{Colors.NC}")
        compare_results(baseline_result, compare_result)
        
        print(f"\n{Colors.GREEN}{Colors.BOLD}✓ Comparison complete!{Colors.NC}")
        print(f"Results saved in: {Colors.CYAN}{results_dir}{Colors.NC}")


if __name__ == '__main__':
    main()
