"""Benchmark result comparison logic."""

import json
from pathlib import Path

from bencher_core.formatters.terminal import Colors, format_time


def load_benchmark_results(path: Path) -> dict[str, dict]:
    """Load benchmark results from a JSON file."""
    with open(path) as f:
        data = json.load(f)
    return {b['name']: b for b in data.get('benchmarks', [])}


def get_base_names(benchmarks: dict, has_mean: bool) -> set[str]:
    """Extract base benchmark names for comparison."""
    names = set()
    for name in benchmarks.keys():
        if has_mean:
            if '_mean' in name:
                names.add(name.replace('_mean', ''))
        else:
            if not any(suffix in name for suffix in ['_median', '_stddev', '_cv']):
                names.add(name)
    return names


def compare_results(baseline_path: Path, compare_path: Path):
    """Compare two benchmark result files and print a formatted table."""
    baseline = load_benchmark_results(baseline_path)
    compare = load_benchmark_results(compare_path)
    
    all_names = sorted(set(baseline.keys()) | set(compare.keys()))
    has_mean = any('_mean' in name for name in all_names)
    
    # Detect suite differences
    baseline_bases = get_base_names(baseline, has_mean)
    compare_bases = get_base_names(compare, has_mean)
    
    only_in_baseline = baseline_bases - compare_bases
    only_in_compare = compare_bases - baseline_bases
    common = baseline_bases & compare_bases
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.CYAN}║                    Benchmark Comparison                      ║{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════╝{Colors.NC}\n")
    
    # Show warnings if suites differ
    if only_in_baseline or only_in_compare:
        print(f"{Colors.YELLOW}⚠  Benchmark suites differ between commits{Colors.NC}\n")
        
        if only_in_baseline:
            print(f"{Colors.CYAN}Only in baseline ({len(only_in_baseline)}):{Colors.NC}")
            for name in sorted(only_in_baseline)[:5]:
                print(f"  • {name}")
            if len(only_in_baseline) > 5:
                print(f"  ... and {len(only_in_baseline) - 5} more")
            print()
        
        if only_in_compare:
            print(f"{Colors.CYAN}Only in compare ({len(only_in_compare)}):{Colors.NC}")
            for name in sorted(only_in_compare)[:5]:
                print(f"  • {name}")
            if len(only_in_compare) > 5:
                print(f"  ... and {len(only_in_compare) - 5} more")
            print()
        
        print(f"{Colors.CYAN}Comparing {len(common)} common benchmarks:{Colors.NC}\n")
    
    # Print header
    print(f"{'Benchmark':<50} {'Baseline':>14} {'Compare':>14} {'Change':>10}")
    print("─" * 90)
    
    for name in all_names:
        # Filter based on result type
        if has_mean:
            if '_mean' not in name:
                continue
            display_name = name.replace('_mean', '')
        else:
            if any(suffix in name for suffix in ['_median', '_stddev', '_cv']):
                continue
            display_name = name
        
        b = baseline.get(name, {})
        c = compare.get(name, {})
        
        b_time = b.get('real_time', 0)
        c_time = c.get('real_time', 0)
        
        # Skip benchmarks not in both
        if b_time <= 0 or c_time <= 0:
            continue
        
        change = ((c_time - b_time) / b_time) * 100
        
        # Color coding
        if change < -5:
            color = Colors.GREEN
            symbol = '▼'
        elif change > 5:
            color = Colors.RED
            symbol = '▲'
        else:
            color = Colors.YELLOW
            symbol = '●'
        
        unit = b.get('time_unit', 'ns')
        print(f"{display_name:<50} {format_time(b_time, unit):>14} {format_time(c_time, unit):>14} {color}{symbol} {change:+.1f}%{Colors.NC}")
    
    print("─" * 90)
    print("\n▼ = improvement (faster), ▲ = regression (slower), ● = within noise margin (±5%)")


def compare_multi_results(result_paths: list[tuple[str, str, Path]]):
    """Compare benchmark results across multiple commits.
    
    Args:
        result_paths: List of (commit_hash, subject, result_path) tuples, ordered oldest to newest.
    """
    if len(result_paths) < 2:
        print(f"{Colors.RED}Error: Need at least 2 commits to compare{Colors.NC}")
        return
    
    # Load all results
    all_results = []
    for commit_hash, subject, path in result_paths:
        results = load_benchmark_results(path)
        all_results.append((commit_hash, subject, results))
    
    # Get all benchmark names from first (oldest) commit
    first_results = all_results[0][2]
    all_names = sorted(first_results.keys())
    has_mean = any('_mean' in name for name in all_names)
    
    # Filter to common benchmarks
    common_names = set(all_names)
    for _, _, results in all_results[1:]:
        common_names &= set(results.keys())
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════════════════════════╗{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.CYAN}║                         Multi-Commit Benchmark Comparison                        ║{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════════════════════════╝{Colors.NC}\n")
    
    # Print commit legend
    print(f"{Colors.BOLD}Commits (oldest → newest):{Colors.NC}")
    for i, (commit_hash, subject, _) in enumerate(all_results):
        marker = "●" if i == 0 else "○"
        print(f"  {marker} {Colors.YELLOW}{commit_hash}{Colors.NC}: {subject}")
    print()
    
    # Calculate column widths
    name_width = 35
    time_width = 12
    change_width = 9
    
    # Print header
    header = f"{'Benchmark':<{name_width}}"
    for commit_hash, _, _ in all_results:
        header += f" {commit_hash:>{time_width}}"
    # Add change columns (one per transition)
    for i in range(1, len(all_results)):
        header += f" {'Δ' + str(i):>{change_width}}"
    print(header)
    print("─" * len(header.replace(Colors.NC, '').replace(Colors.BOLD, '')))
    
    for name in sorted(common_names):
        # Filter based on result type
        if has_mean:
            if '_mean' not in name:
                continue
            display_name = name.replace('_mean', '')
        else:
            if any(suffix in name for suffix in ['_median', '_stddev', '_cv']):
                continue
            display_name = name
        
        # Truncate long names
        if len(display_name) > name_width - 2:
            display_name = display_name[:name_width - 5] + '...'
        
        times = []
        units = []
        for _, _, results in all_results:
            bench = results.get(name, {})
            times.append(bench.get('real_time', 0))
            units.append(bench.get('time_unit', 'ns'))
        
        # Skip if any time is missing
        if any(t <= 0 for t in times):
            continue
        
        # Build row
        row = f"{display_name:<{name_width}}"
        
        # Add time columns
        for t, unit in zip(times, units):
            row += f" {format_time(t, unit):>{time_width}}"
        
        # Add change columns
        for i in range(1, len(times)):
            prev_time = times[i - 1]
            curr_time = times[i]
            change = ((curr_time - prev_time) / prev_time) * 100
            
            if change < -5:
                color = Colors.GREEN
                symbol = '▼'
            elif change > 5:
                color = Colors.RED
                symbol = '▲'
            else:
                color = Colors.YELLOW
                symbol = '●'
            
            row += f" {color}{symbol}{change:+.1f}%{Colors.NC}"
        
        print(row)
    
    # Print footer
    print("─" * 100)
    
    # Print overall change from first to last
    first_total = 0
    last_total = 0
    count = 0
    for name in common_names:
        if has_mean and '_mean' not in name:
            continue
        if not has_mean and any(suffix in name for suffix in ['_median', '_stddev', '_cv']):
            continue
        
        first_bench = all_results[0][2].get(name, {})
        last_bench = all_results[-1][2].get(name, {})
        first_time = first_bench.get('real_time', 0)
        last_time = last_bench.get('real_time', 0)
        
        if first_time > 0 and last_time > 0:
            first_total += first_time
            last_total += last_time
            count += 1
    
    if count > 0 and first_total > 0:
        overall_change = ((last_total - first_total) / first_total) * 100
        if overall_change < -5:
            color = Colors.GREEN
        elif overall_change > 5:
            color = Colors.RED
        else:
            color = Colors.YELLOW
        
        print(f"\n{Colors.BOLD}Overall:{Colors.NC} {color}{overall_change:+.1f}%{Colors.NC} across {count} benchmarks from {all_results[0][0]} → {all_results[-1][0]}")
    
    print("\n▼ = improvement (faster), ▲ = regression (slower), ● = within noise margin (±5%)")
    print("Δ1, Δ2, ... = change from previous commit")
