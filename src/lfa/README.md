# LiDAR Fault Analysis (LFA)

This module provides tools for analyzing LiDAR faults and validating fog effect simulations against real-world data.

## Modules

### Existing Functionality
- **`cli.py`** - Command-line interface for LFA analysis
- **`lfa_pipeline.py`** - Main analysis pipeline
- **`load_data.py`** - Data loading utilities

### Real Fog Validation (New)
Tools for validating simulated fog metrics against real LiDAR data in MCAP format:

- **`mcap_loader.py`** - MCAP file parsing and PointCloud2 extraction
  - `load_mcap_frames()` - Load frames from a single MCAP file
  - `load_directory()` - Load all MCAP files from a directory

- **`fog_metrics.py`** - Fog effect metrics computation
  - `compute_range_binned_counts()` - Aggregate point counts per distance bin
  - `compute_fog_metrics()` - Calculate deletion probabilities from point counts
  - `fit_extinction_coefficient()` - Beer-Lambert extinction coefficient fitting
  - `compute_curve_similarity()` - Compare real vs simulated survival curves

- **`fog_io.py`** - CSV import/export utilities
  - `export_metrics_csv()` - Export per-bin metrics
  - `export_summary_csv()` - Export comparison summary
  - `load_simulation_csv()` - Load simulation metrics for comparison

- **`validation_cli.py`** - CLI for real fog validation
  - Argument parsing for real/simulated data comparison

## Real Fog Validation Workflow

### Key Concepts
- **Aggregate Baseline**: Compares mean point counts over ALL frames (no per-frame matching)
- **Deletion-Focused**: Tracks only point deletion, not backscatter insertion
- **Continuous Curves**: Uses survival probability curves and extinction fits, not thresholds
- **Range Binning**: Analyzes fog effect vs. distance (default: 10m bins, 0-150m range)

### Physics Model
Beer-Lambert extinction: $S(r) = e^{-\beta r}$
- $S(r)$ = Survival probability at range $r$
- $\beta$ = Extinction coefficient (fitted from data)

### Usage Example
```bash
python -m lfa.validation_cli \
  --clean-mcap-dir /path/to/clean/mcap \
  --fog-mcap-dir /path/to/fog/mcap \
  --sim-csv /path/to/simulation/metrics.csv \
  --output-dir ./validation_results
```

### Parameters
- `--clean-mcap-dir` - Directory with clean (fog-free) MCAP files
- `--fog-mcap-dir` - Directory with fog MCAP files
- `--sim-csv` - Simulation metrics CSV for comparison
- `--output-dir` - Output directory for results (default: `./validation_results`)
- `--range-min`, `--range-max`, `--range-step` - Range binning parameters
- `--fit-range-min`, `--fit-range-max` - Valid range for extinction fitting
- `--topic` - MCAP topic name (default: `/velodyne_points`)

### Output Files
- `metrics.csv` - Per-bin metrics (range, counts, survival/deletion probabilities)
- `summary.csv` - Comparison summary (extinction coefficients, curve similarity metrics)

### Metrics Explained
- **RMSE** - Root Mean Squared Error between curves
- **MAE** - Mean Absolute Error
- **Correlation** - Pearson correlation of survival curves
- **Integrated Error** - Area between curves over distance range
