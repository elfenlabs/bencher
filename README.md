# Bencher

A developer tool for comparing [Google Benchmark](https://github.com/google/benchmark) results across git commits. Uses git worktrees to build and benchmark different commits without disrupting your working directory.

## Features

- 🔀 **Git worktree isolation** - Builds happen in separate worktrees, your working directory stays clean
- ⚡ **Build caching** - Reuses previous builds for faster subsequent comparisons
- 📊 **Suite mismatch detection** - Warns when comparing commits with different benchmark sets
- 🎨 **Color-coded output** - Clear improvement/regression indicators
- ⚙️ **Configurable** - Project-specific settings via `.bencher.json`
- 🏃 **Quick mode** - Fast iteration during development

## Installation

```bash
# Clone or copy bencher to a directory in your PATH
cp bencher ~/.local/bin/
chmod +x ~/.local/bin/bencher
```

Or run directly from the project:

```bash
./path/to/bencher
```

## Quick Start

```bash
# In your project directory with Google Benchmark tests:

# 1. Create a config file
bencher --init

# 2. Edit .bencher.json to set your benchmark target
#    "benchmark_target": "my_benchmarks"

# 3. Compare HEAD vs your working directory
bencher

# 4. Quick comparison (faster, less accurate)
bencher --quick
```

## Usage

```
bencher [options] [baseline] [compare]

Arguments:
  baseline    Git ref for baseline (default: HEAD)
  compare     Git ref to compare (default: CURRENT)

Options:
  -q, --quick       Run with minimal iterations (faster)
  -t, --target      Override benchmark target name
  -C, --directory   Run in specified directory
  --init            Create sample .bencher.json config

Special refs:
  CURRENT     Use the current working directory (uncommitted changes)
```

## Examples

```bash
# Compare HEAD vs working directory (most common)
bencher

# Quick comparison for fast iteration
bencher --quick

# Compare two commits
bencher HEAD~1 HEAD

# Compare branches
bencher main feature-branch

# Compare a commit against working directory
bencher HEAD~5 CURRENT

# Override the benchmark target
bencher --target my_other_benchmarks HEAD~1 HEAD

# Run in a different directory
bencher -C /path/to/project
```

## Configuration

Create a `.bencher.json` file in your project root:

```json
{
  "benchmark_target": "benchmarks",
  "build_type": "Release",
  "cmake_generator": "Ninja",
  "cmake_flags": ["-DCMAKE_CXX_FLAGS=-O3 -DNDEBUG"],
  "benchmark_args": [],
  "worktree_dir": ".bench-worktrees",
  "results_dir": ".bench-results"
}
```

### Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `benchmark_target` | (required) | CMake target or executable name |
| `build_type` | `Release` | CMake build type |
| `cmake_generator` | `Ninja` | CMake generator (`Ninja`, `Unix Makefiles`, etc.) |
| `cmake_flags` | `["-DCMAKE_CXX_FLAGS=-O3 -DNDEBUG"]` | Additional CMake flags |
| `benchmark_args` | `[]` | Extra arguments passed to benchmark executable |
| `worktree_dir` | `.bench-worktrees` | Directory for git worktrees |
| `results_dir` | `.bench-results` | Directory for benchmark results |

## Output

Bencher produces a colored table showing:

```
Benchmark                                          Baseline        Compare     Change
──────────────────────────────────────────────────────────────────────────────────────
BM_MyFunction/100                                   1.85 ms        1.42 ms ▼ -23.2%
BM_MyFunction/1000                                 18.50 ms       19.10 ms ● +3.2%
BM_OtherFunction                                    5.20 µs        8.40 µs ▲ +61.5%
──────────────────────────────────────────────────────────────────────────────────────

▼ = improvement (faster), ▲ = regression (slower), ● = within noise margin (±5%)
```

When benchmark suites differ between commits:

```
⚠  Benchmark suites differ between commits

Only in baseline (3):
  • BM_NewFeature/100
  • BM_NewFeature/1000
  • BM_NewFeature/10000

Comparing 15 common benchmarks:
```

## Requirements

- Python 3.9+
- Git
- CMake (or your build system)
- Google Benchmark library in your project

## Adding to .gitignore

```gitignore
.bench-worktrees/
.bench-results/
```

## License

MIT
