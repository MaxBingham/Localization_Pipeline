"""
Comprehensive plotting script for LFL metrics - independent of pipeline.

Plots:
1. Distance-based: Deletion/Backscattering/Modification % vs Point Distance
2. Visibility-based: Deletion/Backscattering/Modification % vs Visibility
3. EVO trajectory plots: Map and localization plots for each visibility
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import argparse
import subprocess
import json
from typing import List, Optional
import numpy as np

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11


def plot_distance_based_metrics(
    distance_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[str] = None,
):
    """Plot deletion/backscattering/modification percentages vs point distance.
    
    Args:
        distance_csv: Path to distance_metrics_*.csv file
        output_dir: Directory to save plots
        visibility_filter: List of visibility values to plot (None = all)
        sequence_filter: Specific sequence to plot (None = all)
    """
    df = pd.read_csv(distance_csv)
    
    if sequence_filter:
        df = df[df['sequence'] == sequence_filter]
    
    if visibility_filter:
        df = df[df['visibility'].isin(visibility_filter)]
    
    # Get unique visibility values for plotting
    visibilities = sorted(df['visibility'].unique())
    
    # Create figure with 3 subplots
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle(f'Fog Effects vs Point Distance (Sequence: {sequence_filter or "All"})', 
                 fontsize=14, fontweight='bold')
    
    metrics = [
        ('deleted_percent', 'Deletion', 'red'),
        ('backscattered_percent', 'Backscattering', 'blue'),
        ('modified_percent', 'Modification', 'green'),
    ]
    
    for ax, (metric, label, color) in zip(axes, metrics):
        for vis in visibilities:
            vis_data = df[df['visibility'] == vis].sort_values('distance_center')
            if len(vis_data) > 0:
                ax.plot(vis_data['distance_center'], vis_data[metric], 
                       marker='o', label=f'V={vis}m', linewidth=2, markersize=4)
        
        ax.set_xlabel('Point Distance (m)', fontsize=12)
        ax.set_ylabel(f'{label} (%)', fontsize=12)
        ax.set_title(f'{label} vs Distance', fontsize=13, fontweight='bold')
        ax.legend(title='Visibility', fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    # Save plot
    output_file = output_dir / f'distance_based_metrics_seq{sequence_filter or "all"}.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()
    
    # Create individual detailed plots for each visibility
    for vis in visibilities:
        fig, ax = plt.subplots(figsize=(10, 6))
        vis_data = df[df['visibility'] == vis].sort_values('distance_center')
        
        if len(vis_data) == 0:
            continue
        
        ax.plot(vis_data['distance_center'], vis_data['deleted_percent'], 
               marker='o', label='Deleted', linewidth=2, markersize=6, color='red')
        ax.plot(vis_data['distance_center'], vis_data['backscattered_percent'], 
               marker='s', label='Backscattered', linewidth=2, markersize=6, color='blue')
        ax.plot(vis_data['distance_center'], vis_data['modified_percent'], 
               marker='^', label='Modified', linewidth=2, markersize=6, color='green')
        
        ax.set_xlabel('Point Distance (m)', fontsize=12)
        ax.set_ylabel('Percentage (%)', fontsize=12)
        ax.set_title(f'Fog Effects vs Distance (Visibility={vis}m)', 
                    fontsize=13, fontweight='bold')
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        
        output_file = output_dir / f'distance_metrics_V{vis}m.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Saved: {output_file}")
        plt.close()


def plot_visibility_based_metrics(
    pc_csv: Path,
    output_dir: Path,
    sequence_filter: Optional[str] = None,
):
    """Plot deletion/backscattering/modification percentages vs visibility.
    
    Args:
        pc_csv: Path to point_cloud_metrics_*.csv file
        output_dir: Directory to save plots
        sequence_filter: Specific sequence to plot (None = all)
    """
    df = pd.read_csv(pc_csv)
    
    if sequence_filter:
        df = df[df['sequence'] == sequence_filter]
    
    # Sort by visibility
    df = df.sort_values('visibility')
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Convert percent columns to float
    df['deleted_percent'] = pd.to_numeric(df['deleted_percent'], errors='coerce')
    df['backscattered_percent'] = pd.to_numeric(df['backscattered_percent'], errors='coerce')
    df['modified_percent'] = pd.to_numeric(df['modified_percent'], errors='coerce')
    
    ax.plot(df['visibility'], df['deleted_percent'], 
           marker='o', label='Deleted', linewidth=2.5, markersize=8, color='red')
    ax.plot(df['visibility'], df['backscattered_percent'], 
           marker='s', label='Backscattered', linewidth=2.5, markersize=8, color='blue')
    ax.plot(df['visibility'], df['modified_percent'], 
           marker='^', label='Modified', linewidth=2.5, markersize=8, color='green')
    
    ax.set_xlabel('Visibility (m)', fontsize=13)
    ax.set_ylabel('Percentage (%)', fontsize=13)
    ax.set_title(f'Fog Effects vs Visibility (Sequence: {sequence_filter or "All"})', 
                fontsize=14, fontweight='bold')
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    output_file = output_dir / f'visibility_based_metrics_seq{sequence_filter or "all"}.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()
    
    # Create separate plots for each metric
    metrics = [
        ('deleted_percent', 'Deletion Rate', 'red'),
        ('backscattered_percent', 'Backscattering Rate', 'blue'),
        ('modified_percent', 'Modification Rate', 'green'),
    ]
    
    for metric, title, color in metrics:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(df['visibility'], df[metric], 
               marker='o', linewidth=3, markersize=10, color=color)
        ax.set_xlabel('Visibility (m)', fontsize=13)
        ax.set_ylabel('Percentage (%)', fontsize=13)
        ax.set_title(f'{title} vs Visibility', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        
        plt.tight_layout()
        
        metric_name = metric.replace('_percent', '')
        output_file = output_dir / f'{metric_name}_vs_visibility.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"Saved: {output_file}")
        plt.close()


def plot_localization_metrics(
    loc_csv: Path,
    output_dir: Path,
    sequence_filter: Optional[str] = None,
):
    """Plot localization metrics (APE/RPE) vs visibility.
    
    Args:
        loc_csv: Path to localization_metrics_*.csv file
        output_dir: Directory to save plots
        sequence_filter: Specific sequence to plot (None = all)
    """
    df = pd.read_csv(loc_csv)
    
    if sequence_filter:
        df = df[df['sequence'] == sequence_filter]
    
    df = df.sort_values('visibility')
    
    # APE metrics
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle(f'Localization Error vs Visibility (Sequence: {sequence_filter or "All"})', 
                 fontsize=14, fontweight='bold')
    
    # APE plot
    axes[0].plot(df['visibility'], df['ape_rmse'], marker='o', label='RMSE', linewidth=2, markersize=6)
    axes[0].plot(df['visibility'], df['ape_mean'], marker='s', label='Mean', linewidth=2, markersize=6)
    axes[0].plot(df['visibility'], df['ape_median'], marker='^', label='Median', linewidth=2, markersize=6)
    axes[0].set_xlabel('Visibility (m)', fontsize=12)
    axes[0].set_ylabel('APE (m)', fontsize=12)
    axes[0].set_title('Absolute Pose Error (APE)', fontsize=13, fontweight='bold')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    axes[0].set_xlim(left=0)
    axes[0].set_ylim(bottom=0)
    
    # RPE plot
    axes[1].plot(df['visibility'], df['rpe_rmse'], marker='o', label='RMSE', linewidth=2, markersize=6)
    axes[1].plot(df['visibility'], df['rpe_mean'], marker='s', label='Mean', linewidth=2, markersize=6)
    axes[1].plot(df['visibility'], df['rpe_median'], marker='^', label='Median', linewidth=2, markersize=6)
    axes[1].set_xlabel('Visibility (m)', fontsize=12)
    axes[1].set_ylabel('RPE (m)', fontsize=12)
    axes[1].set_title('Relative Pose Error (RPE)', fontsize=13, fontweight='bold')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    axes[1].set_xlim(left=0)
    axes[1].set_ylim(bottom=0)
    
    plt.tight_layout()
    
    output_file = output_dir / f'localization_metrics_seq{sequence_filter or "all"}.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()


def generate_evo_plots(
    results_base_dir: Path,
    sequence: str,
    visibilities: List[float],
    output_dir: Path,
):
    """Generate EVO trajectory plots for each visibility level.
    
    Args:
        results_base_dir: Base results directory (e.g., data/results/latest/)
        sequence: KITTI sequence number
        visibilities: List of visibility values to plot
        output_dir: Directory to save plots
    """
    import os
    
    print(f"\nGenerating EVO plots for sequence {sequence}...")
    
    for vis in visibilities:
        # Construct paths to EVO result files
        result_dir = results_base_dir / f"faulty_scans_fog_{vis}_0.0" / sequence
        
        if not result_dir.exists():
            print(f"  Warning: Result directory not found: {result_dir}")
            continue
        
        # Look for EVO result files
        traj_file = None
        for pattern in ["*.zip", "*.tum", "*_trajectory.txt"]:
            matches = list(result_dir.glob(pattern))
            if matches:
                traj_file = matches[0]
                break
        
        if not traj_file:
            print(f"  Warning: No trajectory file found in {result_dir}")
            continue
        
        # Generate trajectory plot using EVO
        print(f"  Generating plot for visibility={vis}m...")
        
        try:
            # Create trajectory map plot
            map_output = output_dir / f"trajectory_map_V{vis}m_seq{sequence}.png"
            cmd_map = [
                "evo_traj", "kitti",
                str(traj_file),
                "--plot",
                "--plot_mode", "xy",
                "--save_plot", str(map_output),
            ]
            subprocess.run(cmd_map, check=True, capture_output=True)
            print(f"    Saved: {map_output}")
            
            # Create 3D trajectory plot
            plot_3d_output = output_dir / f"trajectory_3d_V{vis}m_seq{sequence}.png"
            cmd_3d = [
                "evo_traj", "kitti",
                str(traj_file),
                "--plot",
                "--plot_mode", "xyz",
                "--save_plot", str(plot_3d_output),
            ]
            subprocess.run(cmd_3d, check=True, capture_output=True)
            print(f"    Saved: {plot_3d_output}")
            
        except subprocess.CalledProcessError as e:
            print(f"    Error generating EVO plot: {e}")
        except Exception as e:
            print(f"    Unexpected error: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate comprehensive plots from LFL metrics",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Plot all metrics from a specific run
  python -m lfl.plot_metrics --run_name fog_distance_seq03_20260131_143022
  
  # Plot with visibility filter
  python -m lfl.plot_metrics --run_name fog_distance_seq03_20260131_143022 --visibilities 30 80 130
  
  # Generate EVO plots
  python -m lfl.plot_metrics --run_name fog_distance_seq03_20260131_143022 --evo_plots
        """
    )
    
    parser.add_argument(
        "--run_name",
        required=True,
        help="Run name (e.g., fog_distance_seq03_20260131_143022)"
    )
    parser.add_argument(
        "--results_dir",
        default="results",
        help="Base results directory (default: results)"
    )
    parser.add_argument(
        "--output_dir",
        help="Output directory for plots (default: results/plots/<run_name>)"
    )
    parser.add_argument(
        "--sequence",
        help="Filter by specific sequence (e.g., 03)"
    )
    parser.add_argument(
        "--visibilities",
        type=float,
        nargs="+",
        help="Filter by specific visibility values (e.g., 30 80 130)"
    )
    parser.add_argument(
        "--evo_plots",
        action="store_true",
        help="Generate EVO trajectory plots"
    )
    parser.add_argument(
        "--evo_results_dir",
        default="data/results/latest",
        help="Base directory for EVO results (default: data/results/latest)"
    )
    
    args = parser.parse_args()
    
    # Setup paths
    results_dir = Path(args.results_dir)
    run_name = args.run_name
    
    # Find CSV files
    pc_csv = results_dir / f"point_cloud_metrics_{run_name}.csv"
    loc_csv = results_dir / f"localization_metrics_{run_name}.csv"
    dist_csv = results_dir / f"distance_metrics_{run_name}.csv"
    
    if not pc_csv.exists():
        print(f"Error: Point cloud metrics file not found: {pc_csv}")
        print(f"\nAvailable runs:")
        for f in results_dir.glob("point_cloud_metrics_*.csv"):
            print(f"  {f.stem.replace('point_cloud_metrics_', '')}")
        return 1
    
    # Setup output directory
    if args.output_dir:
        output_dir = Path(args.output_dir)
    else:
        output_dir = results_dir / "plots" / run_name
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*80}")
    print(f"  LFL METRICS PLOTTER")
    print(f"  Run: {run_name}")
    print(f"  Output: {output_dir}")
    print(f"{'='*80}\n")
    
    # Generate plots
    if dist_csv.exists():
        print("Generating distance-based plots...")
        plot_distance_based_metrics(
            dist_csv, 
            output_dir, 
            visibility_filter=args.visibilities,
            sequence_filter=args.sequence
        )
    else:
        print(f"Warning: Distance metrics file not found: {dist_csv}")
    
    print("\nGenerating visibility-based plots...")
    plot_visibility_based_metrics(
        pc_csv,
        output_dir,
        sequence_filter=args.sequence
    )
    
    if loc_csv.exists():
        print("\nGenerating localization metrics plots...")
        plot_localization_metrics(
            loc_csv,
            output_dir,
            sequence_filter=args.sequence
        )
    else:
        print(f"Warning: Localization metrics file not found: {loc_csv}")
    
    # Generate EVO plots if requested
    if args.evo_plots:
        # Extract visibilities from data
        import pandas as pd
        df = pd.read_csv(pc_csv)
        visibilities = sorted(df['visibility'].unique())
        
        if args.visibilities:
            visibilities = [v for v in visibilities if v in args.visibilities]
        
        sequences = [args.sequence] if args.sequence else df['sequence'].unique()
        
        for seq in sequences:
            generate_evo_plots(
                Path(args.evo_results_dir),
                str(seq).zfill(2),
                visibilities,
                output_dir
            )
    
    print(f"\n{'='*80}")
    print(f"  All plots saved to: {output_dir}")
    print(f"{'='*80}\n")
    
    return 0


if __name__ == "__main__":
    exit(main())
