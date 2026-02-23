# Lidar-Fault-Localization — `weather_faults` branch

## Branch overview

| | `weather_faults` (this branch) | `feature/mcap` |
|---|---|---|
| **Purpose** | Evaluate localization under weather faults | MCAP data loading & validation |
| **Intensity** | **Stripped** — only XYZ coordinates are used | Preserved (read as integer) |
| **Data format** | KITTI odometry `.bin` scans | MCAP recordings |
| **Fault models** | Fog, rain, dirt injection | None |
| **Pipeline** | KISS-ICP odometry → EVO pose error metrics | Point cloud validation & comparison |

The key difference: this branch **discards the intensity channel** from LiDAR scans (keeping only XYZ) and injects weather faults (fog/rain) to measure their impact on localization accuracy via APE/RPE metrics.

---

## Installation

```bash
git clone <repository-url>
cd lidar-fault-localization
git checkout weather_faults

chmod +x setup.sh
./setup.sh
```

The setup script handles system dependencies, Python 3.10+ virtual environment, pip packages, and KISS-ICP installation.

Activate the environment:

```bash
source venv/bin/activate
```

---

## Usage

### Single run

```bash
# No fault (baseline)
lfl_pipeline --sequence 07 --data_root data/kitti --fault_model none

# Fog with 50m visibility
lfl_pipeline --sequence 07 --data_root data/kitti --fault_model fog --visibility 50

# Rain at 25 mm/h
lfl_pipeline --sequence 07 --data_root data/kitti --fault_model rain --rain_rate 25
```

### Batch sweep

The runner automatically sweeps through parameter ranges and logs all metrics.

```bash
# Fog sweep — visibility from 30 to 250m in steps of 20 (default)
python -m lfl.runner --fault_model fog --sequence 07 --data_root data/kitti

# Rain sweep — rain rate from 10 to 100 mm/h in steps of 10 (default)
python -m lfl.runner --fault_model rain --sequence 07 --data_root data/kitti

# Custom fog range (start end step)
python -m lfl.runner --fault_model fog --fog_range 10 200 10 --sequence 07

# Custom rain range
python -m lfl.runner --fault_model rain --rain_range 5 50 5 --sequence 07
```

Run across multiple sequences:

```bash
# Multiple specific sequences
python -m lfl.runner --fault_model fog --sequences 00 02 05 07 08 --data_root data/kitti

# All KITTI sequences with ground truth (00-10)
python -m lfl.runner --fault_model fog --sequences 00 01 02 03 04 05 06 07 08 09 10 --data_root data/kitti
```

Additional runner options:

- `--fog_metric distance|chamfer` — fog parameterization metric (default: `distance`)
- `--visualize` — enable visualization during runs

### Generate plots

```bash
python -m lfl.plot_metrics --run_name <run_name> --evo_plots
```

Plots are saved to `results/plots/<run_name>/`.

---

## Results & Output

Every pipeline run (single or batch) writes results into a **timestamped directory** under `results/`:

```
results/
├── latest -> 2026-02-23_13-28-33/   # symlink — always points to the most recent run
├── 2026-02-23_13-28-33/              # individual run directory
│   ├── <seq>_gt_kitti.txt            # ground-truth poses (KITTI format)
│   ├── <seq>_poses_kitti.txt         # estimated poses (KITTI format)
│   ├── config.yml                    # KISS-ICP config used for this run
│   ├── result_metrics.log            # KISS-ICP summary metrics
│   └── evo/
│       ├── ape.zip                   # EVO APE result (Absolute Pose Error)
│       └── rpe.zip                   # EVO RPE result (Relative Pose Error)
├── localization_metrics_<run_name>.csv   # APE/RPE stats across a batch sweep
├── point_cloud_metrics_<run_name>.csv    # point deletion/backscatter stats
└── distance_metrics_<run_name>.csv       # distance-binned fault stats (fog only)
```

### Finding results from the most recent run

The `results/latest` symlink is updated after every run, so you can always access the most recent output without knowing the timestamp:

```bash
ls results/latest/evo/
# ape.zip  rpe.zip
```

### Plotting EVO results

The `ape.zip` and `rpe.zip` files contain serialized EVO result objects. Use `evo_res` to visualize them:

```bash
# Plot APE for the most recent run
evo_res results/latest/evo/ape.zip -p

# Plot RPE for the most recent run
evo_res results/latest/evo/rpe.zip -p

# Save plot to file instead of displaying
evo_res results/latest/evo/ape.zip --save_plot ape_plot.pdf

# Compare APE across multiple runs
evo_res results/2026-02-10_10-12-04/evo/ape.zip results/2026-02-23_13-28-33/evo/ape.zip -p
```

If you ran with `--visualize`, the run directory also contains pre-rendered plots:

```bash
results/latest/evo/ape_xz.png   # APE trajectory overlay (XZ plane)
results/latest/evo/rpe_xz.png   # RPE trajectory overlay (XZ plane)
```

### Batch sweep CSVs

After a batch sweep via `lfl.runner`, aggregate metrics are saved as CSVs in `results/` named with the run parameters:

| File | Contents |
|------|----------|
| `localization_metrics_<run_name>.csv` | APE & RPE (RMSE, mean, median, std) per config |
| `point_cloud_metrics_<run_name>.csv` | Total/deleted/backscattered point counts per config |
| `distance_metrics_<run_name>.csv` | Per-distance-bin fault statistics (fog only) |

The `<run_name>` encodes the fault model, metric, sequences, and timestamp, e.g. `fog_distance_seq00_01_02_03_04_05_06_07_08_09_10_20260223_115616`.
