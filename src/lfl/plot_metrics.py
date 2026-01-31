#!/usr/bin/env python3
"""
Plotting script for Lidar Fault Localization metrics.

Generates plots for:
- Point cloud metrics: deletion rate vs visibility, backscattering vs visibility
- Localization metrics: RPE/APE trajectory visualizations
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import argparse
import numpy as np

def plot_point_cloud_metrics(pc_csv: Path, output_dir: Path):
    """Plot point cloud metrics vs visibility."""
    if not pc_csv.exists():
        print(f"Warning: Point cloud CSV not found: {pc_csv}")
        return

    df = pd.read_csv(pc_csv)
    
    # Filter for fog experiments (visibility > 0)
    fog_data = df[df['visibility'] > 0].copy()
    if fog_data.empty:
        print("No fog data found for point cloud plots")
        return

    # Convert percentages back to floats for plotting (they're already floats, just ensure)
    fog_data['deleted_percent'] = pd.to_numeric(fog_data['deleted_percent'], errors='coerce')
    fog_data['backscattered_percent'] = pd.to_numeric(fog_data['backscattered_percent'], errors='coerce')

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Deletion rate vs visibility
    sns.scatterplot(data=fog_data, x='visibility', y='deleted_percent', ax=ax1, alpha=0.7)
    ax1.set_xlabel('Visibility (m)')
    ax1.set_ylabel('Deletion Rate (%)')
    ax1.set_title('Point Deletion Rate vs Visibility')
    ax1.grid(True, alpha=0.3)

    # Backscattering vs visibility
    sns.scatterplot(data=fog_data, x='visibility', y='backscattered_percent', ax=ax2, alpha=0.7)
    ax2.set_xlabel('Visibility (m)')
    ax2.set_ylabel('Backscattering Rate (%)')
    ax2.set_title('Backscattering Rate vs Visibility')
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'point_cloud_metrics.png', dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Saved point cloud plots to {output_dir / 'point_cloud_metrics.png'}")

def plot_localization_metrics(loc_csv: Path, output_dir: Path):
    """Plot localization metrics."""
    if not loc_csv.exists():
        print(f"Warning: Localization CSV not found: {loc_csv}")
        return

    df = pd.read_csv(loc_csv)
    
    # Filter for fog experiments
    fog_data = df[df['visibility'] > 0].copy()
    if fog_data.empty:
        print("No fog data found for localization plots")
        return

    # Create subplots for APE and RPE metrics
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Localization Error Metrics vs Visibility', fontsize=16)

    metrics = [
        ('ape_rmse', 'APE RMSE (m)', axes[0, 0]),
        ('rpe_rmse', 'RPE RMSE (m)', axes[0, 1]),
        ('ape_mean', 'APE Mean (m)', axes[1, 0]),
        ('rpe_mean', 'RPE Mean (m)', axes[1, 1]),
    ]

    for metric, ylabel, ax in metrics:
        if metric in fog_data.columns:
            sns.scatterplot(data=fog_data, x='visibility', y=metric, ax=ax, alpha=0.7)
            ax.set_xlabel('Visibility (m)')
            ax.set_ylabel(ylabel)
            ax.grid(True, alpha=0.3)
        else:
            ax.text(0.5, 0.5, f'{metric} not found', transform=ax.transAxes, ha='center')

    plt.tight_layout()
    plt.savefig(output_dir / 'localization_metrics.png', dpi=300, bbox_inches='tight')
    plt.close()

    print(f"Saved localization plots to {output_dir / 'localization_metrics.png'}")

def main():
    parser = argparse.ArgumentParser(description="Generate plots for LFL metrics")
    parser.add_argument("--results_dir", default="results", help="Results directory")
    parser.add_argument("--output_dir", default="results/plots", help="Output directory for plots")

    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)

    pc_csv = results_dir / "point_cloud_metrics.csv"
    loc_csv = results_dir / "localization_metrics.csv"

    # Set up matplotlib style
    plt.style.use('default')
    sns.set_palette("husl")

    plot_point_cloud_metrics(pc_csv, output_dir)
    plot_localization_metrics(loc_csv, output_dir)

    print(f"\nPlotting complete. Check {output_dir} for generated plots.")

if __name__ == "__main__":
    main()