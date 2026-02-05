"""
Plotting utilities for MCAP validation metrics.

Individual plotting functions for temporal evolution, sequence comparison,
survival curves, and multi-run analysis.
"""

import argparse
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import csv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from collections import defaultdict


def read_csv_to_dict_list(csv_path: Path) -> List[Dict]:
    """Read CSV file into list of dictionaries."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        return list(reader)


def safe_float(value: str, default: float = np.nan) -> float:
    """Safely convert string to float, handling empty strings."""
    if value == '' or value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def plot_temporal_evolution(detailed_csv: Path, output_dir: Path, 
                            sequence_filter: Optional[str] = None,
                            dpi: int = 150, fmt: str = 'png'):
    """
    Plot temporal evolution of geometric metrics for a sequence.
    
    Creates 4-panel figure showing how chamfer, hausdorff, and intensity
    metrics evolve across frames in a sequence.
    
    Args:
        detailed_csv: Path to keyframe_metrics_detailed.csv
        output_dir: Output directory for plots
        sequence_filter: Optional sequence label to filter (if None, plot all sequences)
        dpi: Figure DPI
        fmt: Output format (png, pdf, svg)
    """
    print(f"\n{'='*70}")
    print(f"TEMPORAL EVOLUTION PLOT")
    print(f"{'='*70}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read data
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        print("⚠ No data found in CSV")
        return
    
    # Group by sequence
    sequences = defaultdict(list)
    for row in data:
        seq_label = row.get('sequence_label', 'unknown')
        sequences[seq_label].append(row)
    
    # Filter sequences if requested
    if sequence_filter:
        if sequence_filter not in sequences:
            print(f"⚠ Sequence '{sequence_filter}' not found. Available: {list(sequences.keys())}")
            return
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    # Plot each sequence
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            print(f"⚠ Sequence '{seq_label}' has only {len(seq_data)} frame(s), skipping temporal plot")
            continue
        
        print(f"\nPlotting sequence: {seq_label} ({len(seq_data)} frames)")
        
        # Extract metrics
        frame_indices = list(range(len(seq_data)))
        chamfer_mean = [safe_float(r['chamfer_mean']) for r in seq_data]
        chamfer_p50 = [safe_float(r['chamfer_p50']) for r in seq_data]
        chamfer_p95 = [safe_float(r['chamfer_p95']) for r in seq_data]
        hausdorff_max = [safe_float(r['hausdorff_max']) for r in seq_data]
        hausdorff_p95 = [safe_float(r['hausdorff_p95']) for r in seq_data]
        intensity_rmse = [safe_float(r['intensity_rmse']) for r in seq_data]
        intensity_mae = [safe_float(r['intensity_mae']) for r in seq_data]
        synth_n_points = [safe_float(r['synth_n_points']) for r in seq_data]
        real_n_points = [safe_float(r['real_n_points']) for r in seq_data]
        
        # Create figure
        fig = plt.figure(figsize=(14, 10))
        gs = gridspec.GridSpec(2, 2, hspace=0.3, wspace=0.3)
        
        # Panel 1: Chamfer distance
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.plot(frame_indices, chamfer_mean, 'o-', label='Mean', linewidth=2, markersize=5)
        ax1.plot(frame_indices, chamfer_p50, 's-', label='Median (p50)', linewidth=1.5, markersize=4, alpha=0.7)
        ax1.plot(frame_indices, chamfer_p95, '^-', label='p95', linewidth=1.5, markersize=4, alpha=0.7)
        ax1.set_xlabel('Frame Index')
        ax1.set_ylabel('Chamfer Distance (m)')
        ax1.set_title('Chamfer Distance Evolution')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Panel 2: Hausdorff distance
        ax2 = fig.add_subplot(gs[0, 1])
        ax2.plot(frame_indices, hausdorff_max, 'o-', label='Max', linewidth=2, markersize=5, color='orangered')
        ax2.plot(frame_indices, hausdorff_p95, 's-', label='p95', linewidth=1.5, markersize=4, alpha=0.7, color='coral')
        ax2.set_xlabel('Frame Index')
        ax2.set_ylabel('Hausdorff Distance (m)')
        ax2.set_title('Hausdorff Distance Evolution')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Panel 3: Intensity metrics
        ax3 = fig.add_subplot(gs[1, 0])
        ax3.plot(frame_indices, intensity_rmse, 'o-', label='RMSE', linewidth=2, markersize=5, color='purple')
        ax3.plot(frame_indices, intensity_mae, 's-', label='MAE', linewidth=1.5, markersize=4, alpha=0.7, color='violet')
        ax3.set_xlabel('Frame Index')
        ax3.set_ylabel('Intensity Error')
        ax3.set_title('Intensity Metrics Evolution')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # Panel 4: Point count ratio
        ax4 = fig.add_subplot(gs[1, 1])
        point_ratio = np.array(synth_n_points) / (np.array(real_n_points) + 1e-9)
        ax4.plot(frame_indices, point_ratio, 'o-', linewidth=2, markersize=5, color='green')
        ax4.axhline(y=1.0, color='red', linestyle='--', alpha=0.5, label='Perfect match')
        ax4.set_xlabel('Frame Index')
        ax4.set_ylabel('Point Count Ratio (Synth/Real)')
        ax4.set_title('Point Count Ratio Evolution')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # Overall title
        fig.suptitle(f'Temporal Evolution: {seq_label}', fontsize=16, fontweight='bold')
        
        # Save
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        output_path = output_dir / f'temporal_evolution_{safe_label}.{fmt}'
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        
        print(f"  ✓ Saved: {output_path.name}")


def plot_sequence_comparison(summary_csv: Path, output_dir: Path,
                             dpi: int = 150, fmt: str = 'png'):
    """
    Plot comparison of metrics across different sequences.
    
    Creates grouped bar chart with error bars comparing aggregated metrics
    across sequences or keyframes.
    
    Args:
        summary_csv: Path to keyframe_metrics_summary.csv
        output_dir: Output directory for plots
        dpi: Figure DPI
        fmt: Output format
    """
    print(f"\n{'='*70}")
    print(f"SEQUENCE COMPARISON PLOT")
    print(f"{'='*70}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read data
    data = read_csv_to_dict_list(summary_csv)
    if not data:
        print("⚠ No data found in CSV")
        return
    
    print(f"\nPlotting comparison for {len(data)} sequences")
    
    # Extract data
    labels = [row.get('sequence_label', f"seq_{i}") for i, row in enumerate(data)]
    
    # Metrics to plot (with error bars if available)
    metrics = {
        'Chamfer Mean': ('chamfer_mean_mean', 'chamfer_mean_std'),
        'Chamfer p95': ('chamfer_p95_mean', 'chamfer_p95_std'),
        'Hausdorff p95': ('hausdorff_p95_mean', 'hausdorff_p95_std'),
        'Intensity RMSE': ('intensity_rmse_mean', 'intensity_rmse_std'),
    }
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()
    
    for idx, (metric_name, (mean_key, std_key)) in enumerate(metrics.items()):
        ax = axes[idx]
        
        # Extract values
        means = [safe_float(row.get(mean_key, '')) for row in data]
        stds = [safe_float(row.get(std_key, '0')) for row in data]
        
        # Filter out NaN
        valid_indices = [i for i, m in enumerate(means) if not np.isnan(m)]
        if not valid_indices:
            ax.text(0.5, 0.5, 'No valid data', ha='center', va='center', transform=ax.transAxes)
            ax.set_title(metric_name)
            continue
        
        valid_labels = [labels[i] for i in valid_indices]
        valid_means = [means[i] for i in valid_indices]
        valid_stds = [stds[i] for i in valid_indices]
        
        # Plot
        x_pos = np.arange(len(valid_labels))
        ax.bar(x_pos, valid_means, yerr=valid_stds, capsize=5, alpha=0.7)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(valid_labels, rotation=45, ha='right')
        ax.set_ylabel(metric_name)
        ax.set_title(metric_name)
        ax.grid(True, alpha=0.3, axis='y')
    
    fig.suptitle('Sequence Comparison: Aggregated Metrics', fontsize=16, fontweight='bold')
    plt.tight_layout()
    
    output_path = output_dir / f'sequence_comparison.{fmt}'
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {output_path.name}")


def plot_survival_curves(range_csv: Path, aggregate_csv: Path, output_dir: Path,
                        dpi: int = 150, fmt: str = 'png'):
    """
    Plot survival probability curves and differences.
    
    Creates 2-panel figure:
    - Top: Survival probability vs range (clean, synth, real)
    - Bottom: Difference (synth - real) vs range
    
    Args:
        range_csv: Path to range_binned_metrics.csv
        aggregate_csv: Path to aggregate_metrics.csv
        output_dir: Output directory
        dpi: Figure DPI
        fmt: Output format
    """
    print(f"\n{'='*70}")
    print(f"SURVIVAL CURVE PLOT")
    print(f"{'='*70}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read range-binned data
    range_data = read_csv_to_dict_list(range_csv)
    if not range_data:
        print("⚠ No data found in range CSV")
        return
    
    # Extract data
    range_centers = [safe_float(row.get('Range_Center', '')) for row in range_data]
    synth_survival = [safe_float(row.get('Synth_Survival', '')) for row in range_data]
    real_survival = [safe_float(row.get('Real_Survival', '')) for row in range_data]
    
    # Read aggregate metrics for β and R²
    beta_synth, beta_real, r2_synth, r2_real = np.nan, np.nan, np.nan, np.nan
    if aggregate_csv.exists():
        agg_data = read_csv_to_dict_list(aggregate_csv)
        for row in agg_data:
            metric = row.get('Metric', '')
            if metric == 'extinction_coefficient_beta':
                beta_synth = safe_float(row.get('Synthetic_Fog', ''))
                beta_real = safe_float(row.get('Real_Fog', ''))
            elif metric == 'beta_r_squared':
                r2_synth = safe_float(row.get('Synthetic_Fog', ''))
                r2_real = safe_float(row.get('Real_Fog', ''))
    
    print(f"\nPlotting survival curves ({len(range_data)} range bins)")
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)
    
    # Panel 1: Survival curves
    ax1.plot(range_centers, synth_survival, 'o-', label='Synthetic Fog', 
             linewidth=2, markersize=6, color='blue')
    ax1.plot(range_centers, real_survival, 's-', label='Real Fog', 
             linewidth=2, markersize=6, color='red')
    ax1.set_ylabel('Survival Probability', fontsize=12)
    ax1.set_title('Point Survival Probability vs Range', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=11)
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim([0, 1.05])
    
    # Add text box with β and R²
    textstr = f'Synthetic: β={beta_synth:.4f}, R²={r2_synth:.4f}\\nReal: β={beta_real:.4f}, R²={r2_real:.4f}'
    ax1.text(0.98, 0.97, textstr, transform=ax1.transAxes, fontsize=10,
             verticalalignment='top', horizontalalignment='right',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Panel 2: Difference
    difference = np.array(synth_survival) - np.array(real_survival)
    ax2.plot(range_centers, difference, 'o-', linewidth=2, markersize=6, color='green')
    ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5, label='Perfect match')
    ax2.fill_between(range_centers, 0, difference, alpha=0.3, color='green')
    ax2.set_xlabel('Range (m)', fontsize=12)
    ax2.set_ylabel('Difference (Synth - Real)', fontsize=12)
    ax2.set_title('Survival Probability Difference', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=11)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    output_path = output_dir / f'survival_curves.{fmt}'
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {output_path.name}")


def plot_intensity_ratios(intensity_csv: Path, output_dir: Path,
                         dpi: int = 150, fmt: str = 'png'):
    """
    Plot intensity attenuation ratios vs range.
    
    Creates 2-panel figure:
    - Top: Mean intensity vs range (clean, synth, real)
    - Bottom: Intensity ratio (fog/clean) vs range
    
    Args:
        intensity_csv: Path to intensity_ratio_by_distance.csv
        output_dir: Output directory
        dpi: Figure DPI
        fmt: Output format
    """
    print(f"\n{'='*70}")
    print(f"INTENSITY RATIO PLOT")
    print(f"{'='*70}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read data
    data = read_csv_to_dict_list(intensity_csv)
    if not data:
        print("⚠ No data found in intensity CSV")
        return
    
    # Extract data
    range_centers = [safe_float(row.get('Range_Center', '')) for row in data]
    clean_intensity = [safe_float(row.get('Clean_Intensity_Mean', '')) for row in data]
    synth_intensity = [safe_float(row.get('Synth_Intensity_Mean', '')) for row in data]
    real_intensity = [safe_float(row.get('Real_Intensity_Mean', '')) for row in data]
    synth_ratio = [safe_float(row.get('Synth_Intensity_Ratio', '')) for row in data]
    real_ratio = [safe_float(row.get('Real_Intensity_Ratio', '')) for row in data]
    
    print(f"\nPlotting intensity ratios ({len(data)} range bins)")
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)
    
    # Panel 1: Absolute intensity
    ax1.plot(range_centers, clean_intensity, 'o-', label='Clean', 
             linewidth=2, markersize=6, color='gray')
    ax1.plot(range_centers, synth_intensity, 's-', label='Synthetic Fog', 
             linewidth=2, markersize=6, color='blue')
    ax1.plot(range_centers, real_intensity, '^-', label='Real Fog', 
             linewidth=2, markersize=6, color='red')
    ax1.set_ylabel('Mean Intensity', fontsize=12)
    ax1.set_title('Mean Intensity vs Range', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=11)
    ax1.grid(True, alpha=0.3)
    
    # Panel 2: Intensity ratios
    ax2.plot(range_centers, synth_ratio, 's-', label='Synthetic / Clean', 
             linewidth=2, markersize=6, color='blue')
    ax2.plot(range_centers, real_ratio, '^-', label='Real / Clean', 
             linewidth=2, markersize=6, color='red')
    ax2.axhline(y=1.0, color='black', linestyle='--', alpha=0.5, label='No attenuation')
    ax2.set_xlabel('Range (m)', fontsize=12)
    ax2.set_ylabel('Intensity Ratio (Fog / Clean)', fontsize=12)
    ax2.set_title('Intensity Attenuation Ratio', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=11)
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim([0, 1.5])
    
    plt.tight_layout()
    
    output_path = output_dir / f'intensity_ratios.{fmt}'
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {output_path.name}")


def plot_individual_metrics(detailed_csv: Path, output_dir: Path,
                           sequence_filter: Optional[str] = None,
                           dpi: int = 150, fmt: str = 'png'):
    """
    Plot each metric individually for detailed comparison.
    
    Creates separate plots for:
    - Chamfer distance (mean, median, p95)
    - Hausdorff distance (max, p95)
    - Intensity metrics (RMSE, MAE)
    - Point count comparison
    
    Args:
        detailed_csv: Path to keyframe_metrics_detailed.csv
        output_dir: Output directory for plots
        sequence_filter: Optional sequence label to filter
        dpi: Figure DPI
        fmt: Output format
    """
    print(f"\n{'='*70}")
    print(f"INDIVIDUAL METRIC PLOTS")
    print(f"{'='*70}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read data
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        print("⚠ No data found in CSV")
        return
    
    # Group by sequence
    sequences = defaultdict(list)
    for row in data:
        seq_label = row.get('sequence_label', 'unknown')
        sequences[seq_label].append(row)
    
    # Filter sequences if requested
    if sequence_filter:
        if sequence_filter not in sequences:
            print(f"⚠ Sequence '{sequence_filter}' not found. Available: {list(sequences.keys())}")
            return
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    # Plot each sequence
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            print(f"⚠ Sequence '{seq_label}' has only {len(seq_data)} frame(s), skipping")
            continue
        
        print(f"\nPlotting individual metrics for: {seq_label} ({len(seq_data)} frames)")
        
        # Extract metrics
        frame_indices = list(range(len(seq_data)))
        
        # --- Chamfer Distance Plot ---
        fig, ax = plt.subplots(figsize=(10, 6))
        chamfer_mean = [safe_float(r['chamfer_mean']) for r in seq_data]
        chamfer_p50 = [safe_float(r['chamfer_p50']) for r in seq_data]
        chamfer_p95 = [safe_float(r['chamfer_p95']) for r in seq_data]
        
        ax.plot(frame_indices, chamfer_mean, 'o-', label='Mean', linewidth=2, markersize=6)
        ax.plot(frame_indices, chamfer_p50, 's-', label='Median (p50)', linewidth=2, markersize=6)
        ax.plot(frame_indices, chamfer_p95, '^-', label='p95', linewidth=2, markersize=6)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Chamfer Distance (m)', fontsize=12)
        ax.set_title(f'Chamfer Distance: {seq_label}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        output_path = output_dir / f'chamfer_distance_{seq_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Saved: {output_path.name}")
        
        # --- Hausdorff Distance Plot ---
        fig, ax = plt.subplots(figsize=(10, 6))
        hausdorff_max = [safe_float(r['hausdorff_max']) for r in seq_data]
        hausdorff_p95 = [safe_float(r['hausdorff_p95']) for r in seq_data]
        
        ax.plot(frame_indices, hausdorff_max, 'o-', label='Max', linewidth=2, markersize=6, color='red')
        ax.plot(frame_indices, hausdorff_p95, 's-', label='p95', linewidth=2, markersize=6, color='orange')
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Hausdorff Distance (m)', fontsize=12)
        ax.set_title(f'Hausdorff Distance: {seq_label}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        output_path = output_dir / f'hausdorff_distance_{seq_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Saved: {output_path.name}")
        
        # --- Intensity Metrics Plot ---
        fig, ax = plt.subplots(figsize=(10, 6))
        intensity_rmse = [safe_float(r['intensity_rmse']) for r in seq_data]
        intensity_mae = [safe_float(r['intensity_mae']) for r in seq_data]
        
        ax.plot(frame_indices, intensity_rmse, 'o-', label='RMSE', linewidth=2, markersize=6, color='purple')
        ax.plot(frame_indices, intensity_mae, 's-', label='MAE', linewidth=2, markersize=6, color='magenta')
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Intensity Error', fontsize=12)
        ax.set_title(f'Intensity Metrics: {seq_label}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        output_path = output_dir / f'intensity_metrics_{seq_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Saved: {output_path.name}")
        
        # --- Point Count Comparison Plot ---
        fig, ax = plt.subplots(figsize=(10, 6))
        synth_n_points = [safe_float(r['synth_n_points']) for r in seq_data]
        real_n_points = [safe_float(r['real_n_points']) for r in seq_data]
        
        ax.plot(frame_indices, synth_n_points, 'o-', label='Synthetic Fog', linewidth=2, markersize=6, color='blue')
        ax.plot(frame_indices, real_n_points, 's-', label='Real Fog', linewidth=2, markersize=6, color='green')
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Point Count', fontsize=12)
        ax.set_title(f'Point Count Comparison: {seq_label}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        output_path = output_dir / f'point_count_{seq_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Saved: {output_path.name}")


def plot_all(input_dir: Path, output_dir: Path, dpi: int = 150, fmt: str = 'png'):
    """
    Generate all applicable plots for a validation run.
    
    Auto-detects available CSV files and generates appropriate plots.
    Includes both combined multi-panel plots and individual metric plots.
    
    Args:
        input_dir: Directory containing validation output CSVs
        output_dir: Output directory for plots
        dpi: Figure DPI
        fmt: Output format
    """
    print(f"\n{'='*70}")
    print(f"GENERATING ALL PLOTS")
    print(f"{'='*70}")
    print(f"Input directory: {input_dir}")
    print(f"Output directory: {output_dir}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Check for available files
    detailed_csv = input_dir / 'keyframe_metrics_detailed.csv'
    summary_csv = input_dir / 'keyframe_metrics_summary.csv'
    range_csv = input_dir / 'range_binned_metrics.csv'
    aggregate_csv = input_dir / 'aggregate_metrics.csv'
    intensity_csv = input_dir / 'intensity_ratio_by_distance.csv'
    
    plots_generated = 0
    
    # Temporal evolution (combined plot)
    if detailed_csv.exists():
        try:
            plot_temporal_evolution(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 1
        except Exception as e:
            print(f"⚠ Error generating temporal evolution plot: {e}")
    
    # Individual metric plots
    if detailed_csv.exists():
        try:
            plot_individual_metrics(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 4  # 4 individual plots
        except Exception as e:
            print(f"⚠ Error generating individual metric plots: {e}")
    
    # Sequence comparison (if summary exists)
    if summary_csv.exists():
        try:
            plot_sequence_comparison(summary_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 1
        except Exception as e:
            print(f"⚠ Error generating sequence comparison plot: {e}")
    
    # Survival curves (if range data exists)
    if range_csv.exists():
        try:
            plot_survival_curves(range_csv, aggregate_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 1
        except Exception as e:
            print(f"⚠ Error generating survival curve plot: {e}")
    
    # Intensity ratios (if intensity data exists)
    if intensity_csv.exists():
        try:
            plot_intensity_ratios(intensity_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 1
        except Exception as e:
            print(f"⚠ Error generating intensity ratio plot: {e}")
    
    print(f"\n{'='*70}")
    print(f"✅ COMPLETE: Generated {plots_generated} plot(s)")
    print(f"{'='*70}\n")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MCAP Validation Plotting Utilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Plot temporal evolution for a sequence
  python -m lfa.mcap_validation.plot_validation temporal \\
      --detailed results/validation/run1/keyframe_metrics_detailed.csv \\
      --output results/validation/run1/plots/

  # Plot sequence comparison
  python -m lfa.mcap_validation.plot_validation sequence \\
      --summary results/validation/run1/keyframe_metrics_summary.csv \\
      --output results/validation/run1/plots/

  # Plot survival curves
  python -m lfa.mcap_validation.plot_validation survival \\
      --range results/validation/run1/range_binned_metrics.csv \\
      --aggregate results/validation/run1/aggregate_metrics.csv \\
      --output results/validation/run1/plots/

  # Plot intensity ratios
  python -m lfa.mcap_validation.plot_validation intensity \\
      --intensity results/validation/run1/intensity_ratio_by_distance.csv \\
      --output results/validation/run1/plots/

  # Generate all available plots
  python -m lfa.mcap_validation.plot_validation all \\
      --input results/validation/run1/ \\
      --output results/validation/run1/plots/
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Plot type')
    
    # Temporal evolution
    temporal_parser = subparsers.add_parser('temporal', help='Temporal evolution plot')
    temporal_parser.add_argument('--detailed', type=Path, required=True,
                                help='Path to keyframe_metrics_detailed.csv')
    temporal_parser.add_argument('--output', type=Path, required=True,
                                help='Output directory')
    temporal_parser.add_argument('--sequence', type=str, default=None,
                                help='Filter to specific sequence label')
    temporal_parser.add_argument('--dpi', type=int, default=150)
    temporal_parser.add_argument('--format', type=str, default='png', choices=['png', 'pdf', 'svg'])
    
    # Sequence comparison
    sequence_parser = subparsers.add_parser('sequence', help='Sequence comparison plot')
    sequence_parser.add_argument('--summary', type=Path, required=True,
                                help='Path to keyframe_metrics_summary.csv')
    sequence_parser.add_argument('--output', type=Path, required=True,
                                help='Output directory')
    sequence_parser.add_argument('--dpi', type=int, default=150)
    sequence_parser.add_argument('--format', type=str, default='png', choices=['png', 'pdf', 'svg'])
    
    # Survival curves
    survival_parser = subparsers.add_parser('survival', help='Survival curve plot')
    survival_parser.add_argument('--range', type=Path, required=True,
                                help='Path to range_binned_metrics.csv')
    survival_parser.add_argument('--aggregate', type=Path, required=True,
                                help='Path to aggregate_metrics.csv')
    survival_parser.add_argument('--output', type=Path, required=True,
                                help='Output directory')
    survival_parser.add_argument('--dpi', type=int, default=150)
    survival_parser.add_argument('--format', type=str, default='png', choices=['png', 'pdf', 'svg'])
    
    # Intensity ratios
    intensity_parser = subparsers.add_parser('intensity', help='Intensity ratio plot')
    intensity_parser.add_argument('--intensity', type=Path, required=True,
                                help='Path to intensity_ratio_by_distance.csv')
    intensity_parser.add_argument('--output', type=Path, required=True,
                                help='Output directory')
    intensity_parser.add_argument('--dpi', type=int, default=150)
    intensity_parser.add_argument('--format', type=str, default='png', choices=['png', 'pdf', 'svg'])
    
    # All plots
    all_parser = subparsers.add_parser('all', help='Generate all available plots')
    all_parser.add_argument('--input', type=Path, required=True,
                           help='Input directory with validation CSVs')
    all_parser.add_argument('--output', type=Path, required=True,
                           help='Output directory for plots')
    all_parser.add_argument('--dpi', type=int, default=150)
    all_parser.add_argument('--format', type=str, default='png', choices=['png', 'pdf', 'svg'])
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Route to appropriate function
    if args.command == 'temporal':
        plot_temporal_evolution(args.detailed, args.output, args.sequence, 
                               args.dpi, args.format)
    elif args.command == 'sequence':
        plot_sequence_comparison(args.summary, args.output, args.dpi, args.format)
    elif args.command == 'survival':
        plot_survival_curves(args.range, args.aggregate, args.output, 
                           args.dpi, args.format)
    elif args.command == 'intensity':
        plot_intensity_ratios(args.intensity, args.output, args.dpi, args.format)
    elif args.command == 'all':
        plot_all(args.input, args.output, args.dpi, args.format)


if __name__ == '__main__':
    main()
