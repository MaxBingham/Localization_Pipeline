# LiDAR Fog Degradation Plotting

Generate publication-quality plots to quantify how fog degrades LiDAR point clouds using pre-computed CSV metrics.

## What it plots
- **Geometry**: deletion, backscattering, modification
- **Intensity**: attenuation vs visibility
- **Range**: effective sensing distance reduction

The plotting code is independent of data generation.

---

## Quick start

### Full analysis (exploration)
```bash
python -m lfl.plot_metrics_comprehensive \
  --pc_csv results/point_cloud_metrics.csv \
  --distance_csv results/distance_metrics.csv \
  --output_dir results/plots \
  --mode comprehensive

