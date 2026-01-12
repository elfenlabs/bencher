# Bencher Roadmap

Future features and improvements for the benchmark comparison tool.

## Quick Wins

These are low-effort, high-value features that can be implemented soon:

### Baseline Pinning
Define a "golden" commit as the baseline for all comparisons.
```bash
bencher --set-baseline abc123
bencher  # Always compares against abc123
```

### Quick-Compare Shorthand
Shorthand syntax for common comparison patterns:
```bash
bencher HEAD~3  # Equivalent to: bencher --multi HEAD~3 HEAD~2 HEAD~1 HEAD
```

### Result Caching
Skip re-running benchmarks for commits with cached results.

### Environment Fingerprinting
Record CPU model, clock speed, OS version, compiler version alongside results for reproducibility.

---

## Analysis & Intelligence

### Statistical Significance
Run benchmarks N times, compute std-dev, and flag regressions only when statistically significant.

### Noise Floor Detection
Auto-detect system's benchmark noise level and warn when deltas are within the noise margin.

### Anomaly Detection
Flag outlier runs that might indicate thermal throttling, background processes, or GC pauses.

### Trend Analysis
Given a range of commits, detect if a metric is *trending* up/down vs. random fluctuation.

### Memory Profiling
Track peak RSS, allocations per iteration (integrate with heaptrack, massif, or custom counters).

---

## CI/CD Integration

### GitHub Actions Integration
Auto-comment on PRs with benchmark comparison tables.

### Threshold-Based Gating
Fail CI if any benchmark regresses by more than X%.
```bash
bencher --fail-on-regression 10  # Fail if >10% regression
```

### JSON/JUnit Output
Export results in formats CI systems can parse for trend graphs.
```bash
bencher --format=json > results.json
bencher --format=junit > results.xml
```

---

## History & Persistence

### SQLite Result Database
Store all benchmark runs with commit, timestamp, machine ID.

### Machine-Specific Baselines
Track that your laptop is 30% slower than CI, normalize comparisons.

### Historical Regression Bisect
Binary search through commit history to find *when* a regression was introduced.
```bash
bencher --bisect --baseline abc123  # Find first commit that regressed
```

---

## Visualization & Reporting

### ASCII Sparklines
Show inline trend graphs in terminal output.

### HTML Report Generation
Self-contained HTML file with interactive charts (Plotly/Chart.js).
```bash
bencher --last 10 --format=html > report.html
```

### Flamegraph Integration
Auto-generate flamegraphs for regression investigations.

### Diff Annotation
Show which functions changed between commits alongside perf delta.

---

## Developer Experience

### Watch Mode
Re-run benchmarks automatically when source files change.
```bash
bencher --watch
```

### Benchmark Tagging
Filter by tags like `@critical`, `@slow`, `@memory`.

### Warm-Up Detection
Auto-detect and exclude warm-up iterations from results.

### CPU Pinning
Pin benchmark process to specific cores for reduced variance.

### Priority/Nice
Run benchmarks at high priority to reduce scheduling noise.

---

## Language/Framework Support

New runners to support different benchmark frameworks:

| Runner | Language | Status |
|--------|----------|--------|
| Google Benchmark | C++ | ✅ Implemented |
| pytest-benchmark | Python | Planned |
| Criterion.rs | Rust | Planned |
| JMH | Java | Planned |
| hyperfine | CLI tools | Planned |

### Custom JSON Schema
Let users write their own benchmark harness as long as it outputs a standard JSON format.

---

## Architecture Notes

The modular refactoring (completed) enables most of these features:

| Feature | Module to Extend |
|---------|------------------|
| New build systems | `bencher_core/builders/` |
| New runners | `bencher_core/runners/` |
| New output formats | `bencher_core/formatters/` |
| Database storage | `bencher_core/storage/` |
| Statistical analysis | `bencher_core/stats.py` |
