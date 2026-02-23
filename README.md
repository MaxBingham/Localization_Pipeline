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

## Output

- `results/point_cloud_metrics.csv` — per-run point deletion/backscatter stats
- `results/localization_metrics.csv` — APE and RPE (RMSE, mean, median, std)
- `results/latest/` — per-scan metrics and survival curves (CSV + JSON)
