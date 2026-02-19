# MCAP Fog Validation Pipeline

Compares **synthetic** fog (simulated from clean LiDAR) against **real** fog recordings to validate the fog model. Outputs distributional metrics, geometric metrics, and optional plots.

---

## 1. Install

```bash
git clone <repo-url>
cd lidar-fault-localization
python -m venv venv
source venv/bin/activate
pip install -e .
pip install mcap mcap-ros2-support
```

## 2. Prepare keyframes (optional)

Create a YAML file that defines MCAP paths and matched time windows:

```yaml
paths:
  clean: /path/to/clean_recording.mcap
  real_fog: /path/to/fog_recording.mcap

keyframes:
  - clean_time: [1770133074.999, 10.0]   # [epoch_start, duration_seconds]
    fog_time:   [1769786269.539, 10.0]
    label: autobahn_matched_sequence
```

## 3. Run — distributional only (Stage 1)

```bash
python -m lfa.mcap_validation.cli \
    --clean data/mcap/clean.mcap \
    --real_fog data/mcap/fog.mcap \
    --visibility 100 \
    --output results/validation
```

## 4. Run — with geometric metrics (Stage 1 + 2)

```bash
python -m lfa.mcap_validation.cli \
    --keyframes matched1.yaml \
    --visibility 100 \
    --save_synthetic \
    --output results/validation
```

When `--keyframes` includes `paths:`, the `--clean` and `--real_fog` flags are optional.

## 5. Run — with plots

```bash
python -m lfa.mcap_validation.cli \
    --keyframes matched1.yaml \
    --visibility 100 \
    --save_synthetic \
    --generate-plots \
    --plot-format pdf --plot-dpi 600 \
    --output results/validation
```

## 6. Trim long recordings

```bash
python -m lfa.mcap_validation.cli \
    --keyframes matched1.yaml \
    --visibility 100 \
    --skip_seconds_clean 5.0 \
    --skip_seconds_fog 10.0 \
    --max_frames_clean 200 \
    --max_frames_fog 200 \
    --output results/validation
```

## Key options

| Flag | Description |
|---|---|
| `--visibility` | Target fog visibility in meters (required) |
| `--save_synthetic` | Enable Stage 2 (geometric metrics) |
| `--keyframes` | YAML with matched frame pairs / sequences |
| `--generate-plots` | Auto-generate plots after validation |
| `--no-sanity-checks` | Skip overlay image generation |
| `--topic` | LiDAR topic (default: `/sensing/lidar/concatenated/pointcloud`) |
| `--voxel_size` | Downsampling voxel size in meters (default: `0.2`) |

## Output

```
results/validation/match1_data_<timestamp>/
├── aggregate_metrics.csv           # extinction coeff, RMSE, correlation
├── range_binned_metrics.csv        # survival/deletion curves by distance
├── intensity_ratio_by_distance.csv # intensity attenuation ratios
├── keyframe_metrics_detailed.csv   # per-frame Chamfer/Hausdorff (Stage 2)
├── keyframe_metrics_summary.csv    # aggregated stats per sequence (Stage 2)
├── sanity_overlays/                # BEV overlay images (Stage 2)
└── plots/                          # generated plots (--generate-plots)
```
