"""
Plotting utilities for MCAP validation metrics.

Publication-quality single-panel figures with consistent color semantics:
- BLUE = Synthetic fog
- RED = Real fog
- GRAY = Clean/reference

All functions generate ONE figure per call (no subplots/gridspec).
"""

import argparse
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import csv
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

# ============================================================================
# GLOBAL COLOR SCHEME (semantic consistency across all plots)
# ============================================================================
COLOR_SYNTHETIC = '#1f77b4'  # Blue
COLOR_REAL = '#d62728'       # Red
COLOR_CLEAN = '#7f7f7f'      # Gray

# Line styles
# Line styles
LINEWIDTH = 2.5
MARKERSIZE = 6
ALPHA_FILL = 0.3
ALPHA_GRID = 0.3


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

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


# ============================================================================
# TEMPORAL EVOLUTION PLOTS (single sequences over time)
# ============================================================================

def plot_chamfer_combined_temporal(detailed_csv: Path, output_dir: Path,
                                   sequence_filter: Optional[str] = None,
                                   dpi: int = 150, fmt: str = 'png'):
    """Plot Chamfer distance (mean/median/p95) over time - COMBINED."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        frame_indices = list(range(len(seq_data)))
        chamfer_mean = [safe_float(r['chamfer_mean']) for r in seq_data]
        chamfer_p50 = [safe_float(r['chamfer_p50']) for r in seq_data]
        chamfer_p95 = [safe_float(r['chamfer_p95']) for r in seq_data]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, chamfer_mean, 'o-', label='Mean',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.plot(frame_indices, chamfer_p50, 's-', label='Median (p50)',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL, alpha=0.8)
        ax.plot(frame_indices, chamfer_p95, '^-', label='p95',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_CLEAN, alpha=0.8)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Chamfer Distance (m)', fontsize=12)
        ax.set_title(f'Chamfer Distance Evolution: {seq_label}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=ALPHA_GRID)
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        output_path = output_dir / f'chamfer_c_temporal_{safe_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_chamfer_individual_temporal(detailed_csv: Path, output_dir: Path,
                                     sequence_filter: Optional[str] = None,
                                     dpi: int = 150, fmt: str = 'png'):
    """Plot Chamfer distance metrics individually over time."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        frame_indices = list(range(len(seq_data)))
        
        # Mean
        chamfer_mean = [safe_float(r['chamfer_mean']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, chamfer_mean, 'o-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Chamfer Distance Mean (m)', fontsize=12)
        ax.set_title(f'Chamfer Mean: {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'chamfer_mean_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()
        
        # Median
        chamfer_p50 = [safe_float(r['chamfer_p50']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, chamfer_p50, 's-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Chamfer Distance Median (m)', fontsize=12)
        ax.set_title(f'Chamfer Median (p50): {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'chamfer_p50_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()
        
        # p95
        chamfer_p95 = [safe_float(r['chamfer_p95']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, chamfer_p95, '^-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_CLEAN)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Chamfer Distance p95 (m)', fontsize=12)
        ax.set_title(f'Chamfer p95: {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'chamfer_p95_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_hausdorff_combined_temporal(detailed_csv: Path, output_dir: Path,
                                     sequence_filter: Optional[str] = None,
                                     dpi: int = 150, fmt: str = 'png'):
    """Plot Hausdorff distance (max/p95) over time - COMBINED."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        frame_indices = list(range(len(seq_data)))
        hausdorff_max = [safe_float(r['hausdorff_max']) for r in seq_data]
        hausdorff_p95 = [safe_float(r['hausdorff_p95']) for r in seq_data]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, hausdorff_max, 'o-', label='Max',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
        ax.plot(frame_indices, hausdorff_p95, 's-', label='p95',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC, alpha=0.8)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Hausdorff Distance (m)', fontsize=12)
        ax.set_title(f'Hausdorff Distance Evolution: {seq_label}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=ALPHA_GRID)
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        output_path = output_dir / f'hausdorff_c_temporal_{safe_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_hausdorff_individual_temporal(detailed_csv: Path, output_dir: Path,
                                       sequence_filter: Optional[str] = None,
                                       dpi: int = 150, fmt: str = 'png'):
    """Plot Hausdorff distance metrics individually over time."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        frame_indices = list(range(len(seq_data)))
        
        # Max
        hausdorff_max = [safe_float(r['hausdorff_max']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, hausdorff_max, 'o-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Hausdorff Distance Max (m)', fontsize=12)
        ax.set_title(f'Hausdorff Max: {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'hausdorff_max_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()
        
        # p95
        hausdorff_p95 = [safe_float(r['hausdorff_p95']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, hausdorff_p95, 's-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Hausdorff Distance p95 (m)', fontsize=12)
        ax.set_title(f'Hausdorff p95: {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'hausdorff_p95_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_intensity_combined_temporal(detailed_csv: Path, output_dir: Path,
                                     sequence_filter: Optional[str] = None,
                                     dpi: int = 150, fmt: str = 'png'):
    """Plot intensity metrics (RMSE/MAE) over time - COMBINED."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        frame_indices = list(range(len(seq_data)))
        intensity_rmse = [safe_float(r['intensity_rmse']) for r in seq_data]
        intensity_mae = [safe_float(r['intensity_mae']) for r in seq_data]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, intensity_rmse, 'o-', label='RMSE',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.plot(frame_indices, intensity_mae, 's-', label='MAE',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL, alpha=0.8)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Intensity Error', fontsize=12)
        ax.set_title(f'Intensity Error Evolution: {seq_label}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=ALPHA_GRID)
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        output_path = output_dir / f'intensity_c_temporal_{safe_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_intensity_individual_temporal(detailed_csv: Path, output_dir: Path,
                                       sequence_filter: Optional[str] = None,
                                       dpi: int = 150, fmt: str = 'png'):
    """Plot intensity metrics individually over time."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        frame_indices = list(range(len(seq_data)))
        
        # RMSE
        intensity_rmse = [safe_float(r['intensity_rmse']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, intensity_rmse, 'o-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Intensity RMSE', fontsize=12)
        ax.set_title(f'Intensity RMSE: {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'intensity_rmse_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()
        
        # MAE
        intensity_mae = [safe_float(r['intensity_mae']) for r in seq_data]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, intensity_mae, 's-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Intensity MAE', fontsize=12)
        ax.set_title(f'Intensity MAE: {seq_label}', fontsize=13, fontweight='bold')
        ax.grid(True, alpha=ALPHA_GRID)
        plt.tight_layout()
        plt.savefig(output_dir / f'intensity_mae_i_temporal_{safe_label}.{fmt}', dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_point_count_temporal(detailed_csv: Path, output_dir: Path,
                              sequence_filter: Optional[str] = None,
                              dpi: int = 150, fmt: str = 'png'):
    """Plot point count comparison (synthetic vs real) over time."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        frame_indices = list(range(len(seq_data)))
        synth_n_points = [safe_float(r['synth_n_points']) for r in seq_data]
        real_n_points = [safe_float(r['real_n_points']) for r in seq_data]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, synth_n_points, 'o-', label='Synthetic Fog',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.plot(frame_indices, real_n_points, 's-', label='Real Fog',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Point Count', fontsize=12)
        ax.set_title(f'Point Count Comparison: {seq_label}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=ALPHA_GRID)
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        output_path = output_dir / f'point_count_temporal_{safe_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()


def plot_point_ratio_temporal(detailed_csv: Path, output_dir: Path,
                              sequence_filter: Optional[str] = None,
                              dpi: int = 150, fmt: str = 'png'):
    """Plot point count ratio (synthetic/real) over time."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(detailed_csv)
    if not data:
        return
    
    sequences = defaultdict(list)
    for row in data:
        sequences[row.get('sequence_label', 'unknown')].append(row)
    
    if sequence_filter and sequence_filter in sequences:
        sequences = {sequence_filter: sequences[sequence_filter]}
    
    for seq_label, seq_data in sequences.items():
        if len(seq_data) < 2:
            continue
        
        frame_indices = list(range(len(seq_data)))
        synth_n_points = [safe_float(r['synth_n_points']) for r in seq_data]
        real_n_points = [safe_float(r['real_n_points']) for r in seq_data]
        point_ratio = np.array(synth_n_points) / (np.array(real_n_points) + 1e-9)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(frame_indices, point_ratio, 'o-',
                linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
        ax.axhline(y=1.0, color=COLOR_CLEAN, linestyle='--', linewidth=2, alpha=0.7, label='Perfect match')
        ax.set_xlabel('Frame Index', fontsize=12)
        ax.set_ylabel('Point Count Ratio (Synth/Real)', fontsize=12)
        ax.set_title(f'Point Count Ratio: {seq_label}', fontsize=13, fontweight='bold')
        ax.legend(fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=ALPHA_GRID)
        
        safe_label = seq_label.replace('/', '_').replace(' ', '_')
        output_path = output_dir / f'point_ratio_temporal_{safe_label}.{fmt}'
        plt.tight_layout()
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()


# ============================================================================
# SEQUENCE COMPARISON PLOTS (aggregate statistics across sequences)
# ============================================================================

def plot_sequence_chamfer_mean(summary_csv: Path, output_dir: Path,
                               dpi: int = 150, fmt: str = 'png'):
    """Plot Chamfer mean comparison across sequences."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(summary_csv)
    if not data:
        return
    
    labels = [row.get('sequence_label', f"seq_{i}") for i, row in enumerate(data)]
    means = [safe_float(row.get('chamfer_mean_mean', '')) for row in data]
    stds = [safe_float(row.get('chamfer_mean_std', '0')) for row in data]
    
    valid_indices = [i for i, m in enumerate(means) if not np.isnan(m)]
    if not valid_indices:
        return
    
    valid_labels = [labels[i] for i in valid_indices]
    valid_means = [means[i] for i in valid_indices]
    valid_stds = [stds[i] for i in valid_indices]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    x_pos = np.arange(len(valid_labels))
    ax.bar(x_pos, valid_means, yerr=valid_stds, capsize=5, alpha=0.7, color=COLOR_SYNTHETIC)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(valid_labels, rotation=45, ha='right')
    ax.set_ylabel('Chamfer Mean (m)', fontsize=12)
    ax.set_title('Chamfer Mean Comparison', fontsize=13, fontweight='bold')
    ax.grid(True, alpha=ALPHA_GRID, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / f'sequence_chamfer_mean.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_sequence_chamfer_p95(summary_csv: Path, output_dir: Path,
                              dpi: int = 150, fmt: str = 'png'):
    """Plot Chamfer p95 comparison across sequences."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(summary_csv)
    if not data:
        return
    
    labels = [row.get('sequence_label', f"seq_{i}") for i, row in enumerate(data)]
    means = [safe_float(row.get('chamfer_p95_mean', '')) for row in data]
    stds = [safe_float(row.get('chamfer_p95_std', '0')) for row in data]
    
    valid_indices = [i for i, m in enumerate(means) if not np.isnan(m)]
    if not valid_indices:
        return
    
    valid_labels = [labels[i] for i in valid_indices]
    valid_means = [means[i] for i in valid_indices]
    valid_stds = [stds[i] for i in valid_indices]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    x_pos = np.arange(len(valid_labels))
    ax.bar(x_pos, valid_means, yerr=valid_stds, capsize=5, alpha=0.7, color=COLOR_REAL)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(valid_labels, rotation=45, ha='right')
    ax.set_ylabel('Chamfer p95 (m)', fontsize=12)
    ax.set_title('Chamfer p95 Comparison', fontsize=13, fontweight='bold')
    ax.grid(True, alpha=ALPHA_GRID, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / f'sequence_chamfer_p95.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_sequence_hausdorff_p95(summary_csv: Path, output_dir: Path,
                                dpi: int = 150, fmt: str = 'png'):
    """Plot Hausdorff p95 comparison across sequences."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(summary_csv)
    if not data:
        return
    
    labels = [row.get('sequence_label', f"seq_{i}") for i, row in enumerate(data)]
    means = [safe_float(row.get('hausdorff_p95_mean', '')) for row in data]
    stds = [safe_float(row.get('hausdorff_p95_std', '0')) for row in data]
    
    valid_indices = [i for i, m in enumerate(means) if not np.isnan(m)]
    if not valid_indices:
        return
    
    valid_labels = [labels[i] for i in valid_indices]
    valid_means = [means[i] for i in valid_indices]
    valid_stds = [stds[i] for i in valid_indices]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    x_pos = np.arange(len(valid_labels))
    ax.bar(x_pos, valid_means, yerr=valid_stds, capsize=5, alpha=0.7, color=COLOR_SYNTHETIC)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(valid_labels, rotation=45, ha='right')
    ax.set_ylabel('Hausdorff p95 (m)', fontsize=12)
    ax.set_title('Hausdorff p95 Comparison', fontsize=13, fontweight='bold')
    ax.grid(True, alpha=ALPHA_GRID, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / f'sequence_hausdorff_p95.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_sequence_intensity_rmse(summary_csv: Path, output_dir: Path,
                                 dpi: int = 150, fmt: str = 'png'):
    """Plot intensity RMSE comparison across sequences."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(summary_csv)
    if not data:
        return
    
    labels = [row.get('sequence_label', f"seq_{i}") for i, row in enumerate(data)]
    means = [safe_float(row.get('intensity_rmse_mean', '')) for row in data]
    stds = [safe_float(row.get('intensity_rmse_std', '0')) for row in data]
    
    valid_indices = [i for i, m in enumerate(means) if not np.isnan(m)]
    if not valid_indices:
        return
    
    valid_labels = [labels[i] for i in valid_indices]
    valid_means = [means[i] for i in valid_indices]
    valid_stds = [stds[i] for i in valid_indices]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    x_pos = np.arange(len(valid_labels))
    ax.bar(x_pos, valid_means, yerr=valid_stds, capsize=5, alpha=0.7, color=COLOR_REAL)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(valid_labels, rotation=45, ha='right')
    ax.set_ylabel('Intensity RMSE', fontsize=12)
    ax.set_title('Intensity RMSE Comparison', fontsize=13, fontweight='bold')
    ax.grid(True, alpha=ALPHA_GRID, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / f'sequence_intensity_rmse.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


# ============================================================================
# SURVIVAL CURVE PLOTS
# ============================================================================

def plot_survival_absolute(range_csv: Path, aggregate_csv: Path, output_dir: Path,
                           dpi: int = 150, fmt: str = 'png'):
    """Plot survival probability vs range (absolute values)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    range_data = read_csv_to_dict_list(range_csv)
    if not range_data:
        return
    
    range_centers = [safe_float(row.get('Range_Center', '')) for row in range_data]
    synth_survival = [safe_float(row.get('Synth_Survival', '')) for row in range_data]
    real_survival = [safe_float(row.get('Real_Survival', '')) for row in range_data]
    
    # Read beta coefficients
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
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(range_centers, synth_survival, 'o-', label='Synthetic Fog',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
    ax.plot(range_centers, real_survival, 's-', label='Real Fog',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
    ax.set_xlabel('Range (m)', fontsize=12)
    ax.set_ylabel('Survival Probability', fontsize=12)
    ax.set_title('Point Survival Probability vs Range', fontsize=13, fontweight='bold')
    ax.legend(fontsize=11, framealpha=0.9)
    ax.grid(True, alpha=ALPHA_GRID)
    ax.set_ylim([0, 1.05])
    
    # Add text box with β and R²
    textstr = f'Synthetic: β={beta_synth:.4f}, R²={r2_synth:.4f}\nReal: β={beta_real:.4f}, R²={r2_real:.4f}'
    ax.text(0.98, 0.97, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig(output_dir / f'survival_absolute.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_survival_difference(range_csv: Path, output_dir: Path,
                             dpi: int = 150, fmt: str = 'png'):
    """Plot survival probability difference (synthetic - real) vs range."""
    output_dir.mkdir(parents=True, exist_ok=True)
    range_data = read_csv_to_dict_list(range_csv)
    if not range_data:
        return
    
    range_centers = [safe_float(row.get('Range_Center', '')) for row in range_data]
    synth_survival = [safe_float(row.get('Synth_Survival', '')) for row in range_data]
    real_survival = [safe_float(row.get('Real_Survival', '')) for row in range_data]
    difference = np.array(synth_survival) - np.array(real_survival)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(range_centers, difference, 'o-',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
    ax.axhline(y=0, color=COLOR_CLEAN, linestyle='--', linewidth=2, alpha=0.7, label='Perfect match')
    ax.fill_between(range_centers, 0, difference, alpha=ALPHA_FILL, color=COLOR_SYNTHETIC)
    ax.set_xlabel('Range (m)', fontsize=12)
    ax.set_ylabel('Survival Difference (Synth − Real)', fontsize=12)
    ax.set_title('Survival Probability Difference', fontsize=13, fontweight='bold')
    ax.legend(fontsize=11, framealpha=0.9)
    ax.grid(True, alpha=ALPHA_GRID)
    
    plt.tight_layout()
    plt.savefig(output_dir / f'survival_difference.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


# ============================================================================
# INTENSITY PLOTS
# ============================================================================

def plot_intensity_absolute(intensity_csv: Path, output_dir: Path,
                            dpi: int = 150, fmt: str = 'png'):
    """Plot absolute mean intensity vs range (clean/synth/real)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(intensity_csv)
    if not data:
        return
    
    range_centers = [safe_float(row.get('Range_Center', '')) for row in data]
    clean_intensity = [safe_float(row.get('Clean_Intensity_Mean', '')) for row in data]
    synth_intensity = [safe_float(row.get('Synth_Intensity_Mean', '')) for row in data]
    real_intensity = [safe_float(row.get('Real_Intensity_Mean', '')) for row in data]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(range_centers, clean_intensity, 'o-', label='Clean',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_CLEAN)
    ax.plot(range_centers, synth_intensity, 's-', label='Synthetic Fog',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
    ax.plot(range_centers, real_intensity, '^-', label='Real Fog',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
    ax.set_xlabel('Range (m)', fontsize=12)
    ax.set_ylabel('Mean Intensity', fontsize=12)
    ax.set_title('Mean Intensity vs Range', fontsize=13, fontweight='bold')
    ax.legend(fontsize=11, framealpha=0.9)
    ax.grid(True, alpha=ALPHA_GRID)
    
    plt.tight_layout()
    plt.savefig(output_dir / f'intensity_absolute.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_intensity_ratio(intensity_csv: Path, output_dir: Path,
                        dpi: int = 150, fmt: str = 'png'):
    """Plot intensity attenuation ratio (fog/clean) vs range."""
    output_dir.mkdir(parents=True, exist_ok=True)
    data = read_csv_to_dict_list(intensity_csv)
    if not data:
        return
    
    range_centers = [safe_float(row.get('Range_Center', '')) for row in data]
    synth_ratio = [safe_float(row.get('Synth_Intensity_Ratio', '')) for row in data]
    real_ratio = [safe_float(row.get('Real_Intensity_Ratio', '')) for row in data]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(range_centers, synth_ratio, 's-', label='Synthetic / Clean',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_SYNTHETIC)
    ax.plot(range_centers, real_ratio, '^-', label='Real / Clean',
            linewidth=LINEWIDTH, markersize=MARKERSIZE, color=COLOR_REAL)
    ax.axhline(y=1.0, color=COLOR_CLEAN, linestyle='--', linewidth=2, alpha=0.7, label='No attenuation')
    ax.set_xlabel('Range (m)', fontsize=12)
    ax.set_ylabel('Intensity Ratio (Fog / Clean)', fontsize=12)
    ax.set_title('Intensity Attenuation Ratio', fontsize=13, fontweight='bold')
    ax.legend(fontsize=11, framealpha=0.9)
    ax.grid(True, alpha=ALPHA_GRID)
    ax.set_ylim([0, 1.5])
    
    plt.tight_layout()
    plt.savefig(output_dir / f'intensity_ratio.{fmt}', dpi=dpi, bbox_inches='tight')
    plt.close()


# ============================================================================
# MAIN ORCHESTRATION
# ============================================================================

def plot_all(input_dir: Path, output_dir: Path, dpi: int = 150, fmt: str = 'png'):
    """
    Generate all applicable plots for a validation run.
    
    Auto-detects available CSV files and generates appropriate plots.
    Generates both combined (_c_) and individual (_i_) versions.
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
    
    # Temporal evolution plots (combined + individual)
    if detailed_csv.exists():
        print("\nGenerating temporal evolution plots...")
        try:
            plot_chamfer_combined_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_chamfer_individual_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_hausdorff_combined_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_hausdorff_individual_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_intensity_combined_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_intensity_individual_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_point_count_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_point_ratio_temporal(detailed_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 8
            print("✓ Temporal plots complete")
        except Exception as e:
            print(f"⚠ Error generating temporal plots: {e}")
    
    # Sequence comparison plots
    if summary_csv.exists():
        print("\nGenerating sequence comparison plots...")
        try:
            plot_sequence_chamfer_mean(summary_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_sequence_chamfer_p95(summary_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_sequence_hausdorff_p95(summary_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_sequence_intensity_rmse(summary_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 4
            print("✓ Sequence comparison plots complete")
        except Exception as e:
            print(f"⚠ Error generating sequence comparison plots: {e}")
    
    # Survival curve plots
    if range_csv.exists():
        print("\nGenerating survival curve plots...")
        try:
            plot_survival_absolute(range_csv, aggregate_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_survival_difference(range_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 2
            print("✓ Survival curve plots complete")
        except Exception as e:
            print(f"⚠ Error generating survival curve plots: {e}")
    
    # Intensity plots
    if intensity_csv.exists():
        print("\nGenerating intensity plots...")
        try:
            plot_intensity_absolute(intensity_csv, output_dir, dpi=dpi, fmt=fmt)
            plot_intensity_ratio(intensity_csv, output_dir, dpi=dpi, fmt=fmt)
            plots_generated += 2
            print("✓ Intensity plots complete")
        except Exception as e:
            print(f"⚠ Error generating intensity plots: {e}")
    
    print(f"\n{'='*70}")
    print(f"✅ COMPLETE: Generated {plots_generated} plot type(s)")
    print(f"{'='*70}\n")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MCAP Validation Plotting Utilities (Publication Quality)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate all available plots (recommended)
  python -m lfa.mcap_validation.plot_validation all \\
      --input results/validation/sequence01_v80_full/20260210_102625/ \\
      --output results/validation/sequence01_v80_full/20260210_102625/plots/

  # High-resolution PDF output
  python -m lfa.mcap_validation.plot_validation all \\
      --input results/validation/run1/ \\
      --output results/validation/run1/plots/ \\
      --format pdf --dpi 300

Color Scheme (consistent across all plots):
  BLUE  = Synthetic fog data
  RED   = Real fog data
  GRAY  = Clean / reference data

Output Files:
  Temporal evolution: chamfer/hausdorff/intensity/point metrics (_c_ combined, _i_ individual)
  Sequence comparison: per-sequence aggregated metrics
  Survival curves: absolute and difference plots
  Intensity plots: absolute and ratio plots
        """
    )
    
    parser.add_argument('command', choices=['all'], help='Generate all available plots')
    parser.add_argument('--input', type=Path, required=True,
                       help='Input directory with validation CSVs')
    parser.add_argument('--output', type=Path, required=True,
                       help='Output directory for plots')
    parser.add_argument('--dpi', type=int, default=150,
                       help='Figure DPI resolution (default: 150, paper: 300)')
    parser.add_argument('--format', type=str, default='png', choices=['png', 'pdf', 'svg'],
                       help='Output format (default: png)')
    
    args = parser.parse_args()
    
    # Always run plot_all
    plot_all(args.input, args.output, args.dpi, args.format)


if __name__ == '__main__':
    main()
