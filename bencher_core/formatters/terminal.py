"""Terminal formatting utilities for bencher."""


class Colors:
    """ANSI color codes for terminal output."""
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    CYAN = '\033[0;36m'
    BOLD = '\033[1m'
    NC = '\033[0m'  # No Color


def print_header():
    """Print the tool header."""
    print(f"{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.CYAN}║                    Bencher - Benchmark Comparison            ║{Colors.NC}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════╝{Colors.NC}")
    print()


def format_time(t: float, unit: str) -> str:
    """Format time with auto-scaling units."""
    # Convert to nanoseconds
    if unit == 'us':
        t = t * 1000
    elif unit == 'ms':
        t = t * 1e6
    
    # Auto-scale for display
    if t >= 1e9:
        return f"{t/1e9:.2f} s"
    elif t >= 1e6:
        return f"{t/1e6:.2f} ms"
    elif t >= 1e3:
        return f"{t/1e3:.2f} µs"
    else:
        return f"{t:.1f} ns"
