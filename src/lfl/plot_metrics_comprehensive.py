"""
Comprehensive plotting module for LiDAR point cloud degradation analysis under fog.

This module generates publication-quality plots that quantify how fog impacts geometry,
intensity, and effective sensing range. It is designed to be independent of the data
generation pipeline and operates on pre-computed CSV metrics.

Expected CSV Schema:
-------------------
1. point_cloud_metrics_*.csv:
   - timestamp, sequence, fault_model, visibility, rain_rate
   - total_frames, total_points
   - deleted_points, deleted_percent
   - backscattered_points, backscattered_percent
   - modified_points, modified_percent
   - intensity_atten_mean, intensity_atten_median, intensity_atten_std

2. distance_metrics_*.csv:
   - timestamp, sequence, fault_model, visibility, rain_rate
   - distance_min, distance_max, distance_center
   - total_points, modified_points, modified_percent
   - deleted_points, deleted_percent
   - backscattered_points, backscattered_percent

3. localization_metrics_*.csv:
   - timestamp, sequence, fault_model, visibility, rain_rate
   - ape_rmse, ape_mean, ape_median, ape_std
   - rpe_rmse, rpe_mean, rpe_median, rpe_std

Key Validation Metrics:
-----------------------
- Deletion (%) – mean percentage of removed points
- Backscattering (%) – mean percentage of fog-induced returns
- Modification (%) – mean percentage of geometrically altered points
- Intensity – mean and median intensity ratio (fog / clear)
- Range reduction – effective sensing range (e.g. 95th percentile distance)

Plot Groups:
------------
A. Visibility Severity Comparison
B. Distance-Based Severity Analysis
C. Binned Distance Statistics (Detailed View)
D. Range Reduction Effects
E. Intensity–Geometry Coupling (Advanced)
F. Minimal Reporting Set (for publications)
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Union, Callable
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import warnings

# Publication-quality style configuration
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 13
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 14

# Color palette for consistency
COLORS = {
    'deletion': '#D32F2F',       # Red
    'backscatter': '#1976D2',    # Blue
    'modification': '#388E3C',   # Green
    'intensity': '#F57C00',      # Orange
    'range': '#7B1FA2',          # Purple
    'clear': '#424242',          # Dark gray
    'fog_light': '#90CAF9',      # Light blue
    'fog_medium': '#42A5F5',     # Medium blue
    'fog_heavy': '#1565C0',      # Dark blue
}

# Key comparison visibilities (in meters)
KEY_VISIBILITIES = [30, 130, 230]


# ============================================================================
# DATA LOADING AND PREPROCESSING UTILITIES
# ============================================================================

def load_and_filter_data(
    csv_path: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
) -> pd.DataFrame:
    """
    Load CSV data and apply optional filters.
    
    Args:
        csv_path: Path to CSV file
        visibility_filter: List of visibility values to include (None = all)
        sequence_filter: Sequence(s) to include (None = all)
    
    Returns:
        Filtered DataFrame
    """
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    df = pd.read_csv(csv_path)
    
    # Apply visibility filter
    if visibility_filter is not None:
        df = df[df['visibility'].isin(visibility_filter)]
    
    # Apply sequence filter
    if sequence_filter is not None:
        if isinstance(sequence_filter, str):
            sequence_filter = [sequence_filter]
        df = df[df['sequence'].isin(sequence_filter)]
    
    return df


def aggregate_by_visibility(
    df: pd.DataFrame,
    metric_cols: List[str],
    agg_func: Union[str, Callable] = 'mean'
) -> pd.DataFrame:
    """
    Aggregate metrics by visibility level.
    
    Args:
        df: DataFrame with metrics
        metric_cols: List of column names to aggregate
        agg_func: Aggregation function ('mean', 'median', 'std', or callable)
    
    Returns:
        Aggregated DataFrame indexed by visibility
    """
    return df.groupby('visibility')[metric_cols].agg(agg_func).reset_index()


def normalize_metrics(
    df: pd.DataFrame,
    metric_cols: List[str],
    method: str = 'minmax'
) -> pd.DataFrame:
    """
    Normalize metric columns for comparison.
    
    Args:
        df: DataFrame with metrics
        metric_cols: Columns to normalize
        method: 'minmax' (0-1) or 'zscore' (standardize)
    
    Returns:
        DataFrame with normalized columns (adds '_norm' suffix)
    """
    df_norm = df.copy()
    
    for col in metric_cols:
        if method == 'minmax':
            min_val = df[col].min()
            max_val = df[col].max()
            if max_val > min_val:
                df_norm[f'{col}_norm'] = (df[col] - min_val) / (max_val - min_val)
            else:
                df_norm[f'{col}_norm'] = 0.0
        elif method == 'zscore':
            mean_val = df[col].mean()
            std_val = df[col].std()
            if std_val > 0:
                df_norm[f'{col}_norm'] = (df[col] - mean_val) / std_val
            else:
                df_norm[f'{col}_norm'] = 0.0
    
    return df_norm


# ============================================================================
# A. VISIBILITY SEVERITY COMPARISON
# ============================================================================

def plot_all_metrics_vs_visibility(
    pc_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    normalize: bool = True,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Plot all key metrics vs visibility on a single plot (normalized).
    
    This provides an overview of how different degradation modes scale with visibility.
    Useful for quickly identifying which effects dominate at different visibility levels.
    
    Args:
        pc_csv: Path to point_cloud_metrics CSV
        output_dir: Directory to save plot
        visibility_filter: Optional list of visibilities to include
        sequence_filter: Optional sequence(s) to include
        normalize: If True, normalize all metrics to [0, 1] for comparison
        save_format: Output format ('png', 'pdf', 'svg')
        dpi: Resolution for raster formats
    """
    df = load_and_filter_data(pc_csv, visibility_filter, sequence_filter)
    
    # Convert percentage strings to float if needed
    for col in ['deleted_percent', 'backscattered_percent', 'modified_percent']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Aggregate by visibility
    metric_cols = ['deleted_percent', 'backscattered_percent', 'modified_percent',
                   'intensity_atten_mean']
    df_agg = aggregate_by_visibility(df, metric_cols, 'mean')
    
    # Normalize if requested
    if normalize:
        df_agg = normalize_metrics(df_agg, metric_cols, method='minmax')
        suffix = '_norm'
        ylabel = 'Normalized Metric Value'
    else:
        suffix = ''
        ylabel = 'Metric Value'
    
    # Create plot
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(df_agg['visibility'], df_agg[f'deleted_percent{suffix}'],
            marker='o', linewidth=2.5, markersize=8, color=COLORS['deletion'],
            label='Deletion')
    ax.plot(df_agg['visibility'], df_agg[f'backscattered_percent{suffix}'],
            marker='s', linewidth=2.5, markersize=8, color=COLORS['backscatter'],
            label='Backscattering')
    ax.plot(df_agg['visibility'], df_agg[f'modified_percent{suffix}'],
            marker='^', linewidth=2.5, markersize=8, color=COLORS['modification'],
            label='Modification')
    ax.plot(df_agg['visibility'], df_agg[f'intensity_atten_mean{suffix}'],
            marker='d', linewidth=2.5, markersize=8, color=COLORS['intensity'],
            label='Intensity Attenuation')
    
    ax.set_xlabel('Visibility (m)', fontweight='bold')
    ax.set_ylabel(ylabel, fontweight='bold')
    ax.set_title('Fog Impact: All Metrics vs Visibility', fontweight='bold', pad=15)
    ax.legend(loc='best', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlim(left=0)
    if normalize:
        ax.set_ylim(0, 1.05)
    else:
        ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    # Save
    seq_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    output_file = output_dir / f'all_metrics_vs_visibility{seq_label}.{save_format}'
    plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


def plot_individual_metric_vs_visibility(
    pc_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Create separate plots for each metric vs visibility.
    
    Provides detailed view of each degradation mode with appropriate scaling.
    Use this for detailed analysis of individual effects.
    
    Args:
        pc_csv: Path to point_cloud_metrics CSV
        output_dir: Directory to save plots
        visibility_filter: Optional list of visibilities
        sequence_filter: Optional sequence(s) to include
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(pc_csv, visibility_filter, sequence_filter)
    
    # Convert percentage strings to float
    for col in ['deleted_percent', 'backscattered_percent', 'modified_percent']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Aggregate by visibility
    metric_cols = ['deleted_percent', 'backscattered_percent', 'modified_percent',
                   'intensity_atten_mean', 'intensity_atten_median']
    df_agg = aggregate_by_visibility(df, metric_cols, 'mean')
    
    # Define metrics to plot
    metrics = [
        ('deleted_percent', 'Deletion Rate vs Visibility', 'Deletion (%)', COLORS['deletion']),
        ('backscattered_percent', 'Backscattering Rate vs Visibility', 'Backscattering (%)', COLORS['backscatter']),
        ('modified_percent', 'Modification Rate vs Visibility', 'Modification (%)', COLORS['modification']),
        ('intensity_atten_mean', 'Intensity Attenuation vs Visibility', 'Mean Intensity Ratio', COLORS['intensity']),
    ]
    
    seq_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    
    for metric_col, title, ylabel, color in metrics:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(df_agg['visibility'], df_agg[metric_col],
                marker='o', linewidth=3, markersize=10, color=color,
                markeredgewidth=2, markeredgecolor='white')
        
        # Add shaded region for key visibility thresholds
        if len(df_agg) > 0:
            ax.axvspan(0, 50, alpha=0.1, color='red', label='Heavy fog')
            ax.axvspan(50, 150, alpha=0.1, color='yellow', label='Moderate fog')
            ax.axvspan(150, df_agg['visibility'].max(), alpha=0.1, color='green', label='Light fog')
        
        ax.set_xlabel('Visibility (m)', fontweight='bold')
        ax.set_ylabel(ylabel, fontweight='bold')
        ax.set_title(title, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        ax.legend(loc='best', frameon=True, shadow=True)
        
        plt.tight_layout()
        
        metric_name = metric_col.replace('_percent', '').replace('_mean', '').replace('_', '-')
        output_file = output_dir / f'{metric_name}_vs_visibility{seq_label}.{save_format}'
        plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()


# ============================================================================
# B. DISTANCE-BASED SEVERITY ANALYSIS
# ============================================================================

def plot_metrics_vs_distance(
    distance_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    key_visibilities: List[float] = KEY_VISIBILITIES,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Plot individual metrics vs binned distance for key visibility levels.
    
    Shows how degradation varies with distance from sensor at different fog severities.
    Useful for understanding near-field vs far-field behavior.
    
    Args:
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plots
        visibility_filter: Optional visibility filter (applied after key_visibilities)
        sequence_filter: Optional sequence(s)
        key_visibilities: Specific visibilities to compare (default: 30, 130, 230)
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(distance_csv, visibility_filter, sequence_filter)
    
    # Filter to key visibilities
    df = df[df['visibility'].isin(key_visibilities)]
    
    # Convert percentages
    for col in ['deleted_percent', 'backscattered_percent', 'modified_percent']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Define metrics
    metrics = [
        ('deleted_percent', 'Deletion Rate vs Distance', 'Deletion (%)', COLORS['deletion']),
        ('backscattered_percent', 'Backscattering Rate vs Distance', 'Backscattering (%)', COLORS['backscatter']),
        ('modified_percent', 'Modification Rate vs Distance', 'Modification (%)', COLORS['modification']),
    ]
    
    seq_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    
    for metric_col, title, ylabel, base_color in metrics:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Color intensity based on visibility
        colors_map = {
            key_visibilities[0]: COLORS['fog_heavy'],
            key_visibilities[1]: COLORS['fog_medium'],
            key_visibilities[2]: COLORS['fog_light'],
        }
        
        for vis in sorted(df['visibility'].unique()):
            vis_data = df[df['visibility'] == vis].sort_values('distance_center')
            if len(vis_data) > 0:
                color = colors_map.get(vis, base_color)
                ax.plot(vis_data['distance_center'], vis_data[metric_col],
                        marker='o', label=f'V={vis}m', linewidth=2.5, markersize=6,
                        color=color)
        
        ax.set_xlabel('Distance (m)', fontweight='bold')
        ax.set_ylabel(ylabel, fontweight='bold')
        ax.set_title(title, fontweight='bold', pad=15)
        ax.legend(title='Visibility', loc='best', frameon=True, shadow=True)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        
        plt.tight_layout()
        
        metric_name = metric_col.replace('_percent', '')
        output_file = output_dir / f'{metric_name}_vs_distance{seq_label}.{save_format}'
        plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
        print(f"✓ Saved: {output_file}")
        plt.close()


def plot_combined_distance_analysis(
    distance_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    key_visibilities: List[float] = KEY_VISIBILITIES,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Create multi-metric combined plot with subplots for distance analysis.
    
    Provides comprehensive view of all degradation modes vs distance on one figure.
    Ideal for comparing relative importance of different effects across distance ranges.
    
    Args:
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plot
        visibility_filter: Optional visibility filter
        sequence_filter: Optional sequence(s)
        key_visibilities: Visibilities to compare
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(distance_csv, visibility_filter, sequence_filter)
    df = df[df['visibility'].isin(key_visibilities)]
    
    # Convert percentages
    for col in ['deleted_percent', 'backscattered_percent', 'modified_percent']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Create figure with subplots
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    seq_label = f"Seq {'_'.join(map(str, sequence_filter))}" if sequence_filter else "All Sequences"
    fig.suptitle(f'Distance-Based Degradation Analysis ({seq_label})',
                 fontsize=15, fontweight='bold')
    
    metrics = [
        ('deleted_percent', 'Deletion', COLORS['deletion']),
        ('backscattered_percent', 'Backscattering', COLORS['backscatter']),
        ('modified_percent', 'Modification', COLORS['modification']),
    ]
    
    colors_map = {
        key_visibilities[0]: COLORS['fog_heavy'],
        key_visibilities[1]: COLORS['fog_medium'],
        key_visibilities[2]: COLORS['fog_light'],
    }
    
    for ax, (metric_col, label, base_color) in zip(axes, metrics):
        for vis in sorted(df['visibility'].unique()):
            vis_data = df[df['visibility'] == vis].sort_values('distance_center')
            if len(vis_data) > 0:
                color = colors_map.get(vis, base_color)
                ax.plot(vis_data['distance_center'], vis_data[metric_col],
                        marker='o', label=f'{vis}m', linewidth=2, markersize=5,
                        color=color)
        
        ax.set_xlabel('Distance (m)', fontweight='bold')
        ax.set_ylabel(f'{label} (%)', fontweight='bold')
        ax.set_title(label, fontweight='bold')
        ax.legend(title='Visibility', fontsize=9, loc='best')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    seq_file_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    output_file = output_dir / f'combined_distance_analysis{seq_file_label}.{save_format}'
    plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


# ============================================================================
# C. BINNED DISTANCE STATISTICS (DETAILED VIEW)
# ============================================================================

def plot_distance_statistics_detailed(
    distance_csv: Path,
    output_dir: Path,
    visibility: float,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    show_variance: bool = True,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Create detailed binned distance statistics plot for a specific visibility.
    
    Shows mean/median with error bars or shaded regions for variance/IQR.
    Use this to understand statistical distribution of metrics across distance bins.
    
    Args:
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plot
        visibility: Single visibility level to analyze
        sequence_filter: Optional sequence(s)
        show_variance: If True, show variance/std as shaded region
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(distance_csv, [visibility], sequence_filter)
    
    # Convert percentages
    for col in ['deleted_percent', 'backscattered_percent', 'modified_percent']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Aggregate by distance bin (compute mean and std)
    metrics = ['deleted_percent', 'backscattered_percent', 'modified_percent']
    df_grouped = df.groupby('distance_center')[metrics].agg(['mean', 'std']).reset_index()
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    colors = [COLORS['deletion'], COLORS['backscatter'], COLORS['modification']]
    labels = ['Deletion', 'Backscattering', 'Modification']
    
    for i, (metric, color, label) in enumerate(zip(metrics, colors, labels)):
        mean_vals = df_grouped[(metric, 'mean')]
        std_vals = df_grouped[(metric, 'std')]
        distances = df_grouped['distance_center']
        
        ax.plot(distances, mean_vals, marker='o', linewidth=2.5, markersize=7,
                color=color, label=label)
        
        if show_variance:
            ax.fill_between(distances,
                            mean_vals - std_vals,
                            mean_vals + std_vals,
                            alpha=0.2, color=color)
    
    seq_label = f"Seq {'_'.join(map(str, sequence_filter))}" if sequence_filter else "All Sequences"
    ax.set_xlabel('Distance Bin Center (m)', fontweight='bold')
    ax.set_ylabel('Percentage (%)', fontweight='bold')
    ax.set_title(f'Detailed Distance Statistics (Visibility={visibility}m, {seq_label})',
                 fontweight='bold', pad=15)
    ax.legend(loc='best', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    seq_file_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    output_file = output_dir / f'distance_stats_detailed_V{visibility}m{seq_file_label}.{save_format}'
    plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


# ============================================================================
# D. RANGE REDUCTION EFFECTS
# ============================================================================

def plot_effective_range_vs_visibility(
    distance_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    percentile: float = 95.0,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Plot effective sensing range vs visibility.
    
    Effective range is defined as the distance at which a certain percentile
    of points still exist (e.g., 95th percentile distance with non-zero points).
    This quantifies the range reduction effect of fog.
    
    Args:
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plot
        visibility_filter: Optional visibility filter
        sequence_filter: Optional sequence(s)
        percentile: Percentile for effective range (default: 95)
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(distance_csv, visibility_filter, sequence_filter)
    
    # Convert percentages
    for col in ['deleted_percent', 'modified_percent', 'backscattered_percent']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Compute effective range per visibility
    # Define effective range as distance where cumulative points reach percentile
    effective_ranges = []
    
    for vis in sorted(df['visibility'].unique()):
        vis_data = df[df['visibility'] == vis].sort_values('distance_center')
        
        if len(vis_data) == 0:
            continue
        
        # Cumulative sum of total points
        cumsum_points = vis_data['total_points'].cumsum()
        total_all = cumsum_points.iloc[-1]
        
        if total_all > 0:
            target_count = total_all * (percentile / 100.0)
            # Find distance where cumsum reaches target
            idx = (cumsum_points >= target_count).idxmax()
            eff_range = vis_data.loc[idx, 'distance_center']
        else:
            eff_range = 0.0
        
        effective_ranges.append({'visibility': vis, 'effective_range': eff_range})
    
    df_range = pd.DataFrame(effective_ranges)
    
    if len(df_range) == 0:
        print("Warning: No effective range data computed.")
        return
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(df_range['visibility'], df_range['effective_range'],
            marker='o', linewidth=3, markersize=10, color=COLORS['range'],
            markeredgewidth=2, markeredgecolor='white')
    
    # Add reference line (y=x) for no degradation
    max_val = max(df_range['visibility'].max(), df_range['effective_range'].max())
    ax.plot([0, max_val], [0, max_val], 'k--', alpha=0.3, linewidth=2,
            label='No degradation (1:1)')
    
    seq_label = f"Seq {'_'.join(map(str, sequence_filter))}" if sequence_filter else "All Sequences"
    ax.set_xlabel('Visibility (m)', fontweight='bold')
    ax.set_ylabel(f'Effective Range (m, {percentile}th percentile)', fontweight='bold')
    ax.set_title(f'Sensing Range Reduction ({seq_label})', fontweight='bold', pad=15)
    ax.legend(loc='best', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    seq_file_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    output_file = output_dir / f'effective_range_vs_visibility{seq_file_label}.{save_format}'
    plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


def plot_distance_distribution_cdf(
    distance_csv: Path,
    output_dir: Path,
    key_visibilities: List[float] = KEY_VISIBILITIES,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Plot cumulative distribution function (CDF) of point distances for key visibilities.
    
    Shows how the distribution of point cloud density shifts with fog severity.
    Steep CDF indicates most points at close range; shallow indicates broader distribution.
    
    Args:
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plot
        key_visibilities: Visibilities to compare (default: 30, 130, 230)
        sequence_filter: Optional sequence(s)
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(distance_csv, key_visibilities, sequence_filter)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors_map = {
        key_visibilities[0]: COLORS['fog_heavy'],
        key_visibilities[1]: COLORS['fog_medium'],
        key_visibilities[2]: COLORS['fog_light'],
    }
    
    for vis in sorted(df['visibility'].unique()):
        vis_data = df[df['visibility'] == vis].sort_values('distance_center')
        
        if len(vis_data) == 0:
            continue
        
        # Compute CDF
        cumsum_points = vis_data['total_points'].cumsum()
        total_all = cumsum_points.iloc[-1]
        
        if total_all > 0:
            cdf = cumsum_points / total_all
            color = colors_map.get(vis, COLORS['range'])
            ax.plot(vis_data['distance_center'], cdf,
                    linewidth=2.5, label=f'V={vis}m', color=color)
    
    # Add percentile reference lines
    ax.axhline(0.95, color='gray', linestyle='--', alpha=0.5, label='95th percentile')
    ax.axhline(0.50, color='gray', linestyle=':', alpha=0.5, label='Median')
    
    seq_label = f"Seq {'_'.join(map(str, sequence_filter))}" if sequence_filter else "All Sequences"
    ax.set_xlabel('Distance (m)', fontweight='bold')
    ax.set_ylabel('Cumulative Fraction of Points', fontweight='bold')
    ax.set_title(f'Distance Distribution CDF ({seq_label})', fontweight='bold', pad=15)
    ax.legend(loc='best', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlim(left=0)
    ax.set_ylim(0, 1)
    
    plt.tight_layout()
    
    seq_file_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    output_file = output_dir / f'distance_cdf{seq_file_label}.{save_format}'
    plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


# ============================================================================
# E. INTENSITY–GEOMETRY COUPLING (ADVANCED)
# ============================================================================

def plot_intensity_vs_visibility(
    pc_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Plot intensity statistics (mean, median, std) vs visibility.
    
    Intensity attenuation is a key indicator of fog severity and correlates
    with geometric degradation. This plot validates the intensity model.
    
    Args:
        pc_csv: Path to point_cloud_metrics CSV
        output_dir: Directory to save plot
        visibility_filter: Optional visibility filter
        sequence_filter: Optional sequence(s)
        save_format: Output format
        dpi: Resolution
    """
    df = load_and_filter_data(pc_csv, visibility_filter, sequence_filter)
    
    # Convert to numeric
    for col in ['intensity_atten_mean', 'intensity_atten_median', 'intensity_atten_std']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Aggregate by visibility
    metric_cols = ['intensity_atten_mean', 'intensity_atten_median', 'intensity_atten_std']
    df_agg = aggregate_by_visibility(df, metric_cols, 'mean')
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(df_agg['visibility'], df_agg['intensity_atten_mean'],
            marker='o', linewidth=2.5, markersize=8, color=COLORS['intensity'],
            label='Mean Intensity Ratio')
    ax.plot(df_agg['visibility'], df_agg['intensity_atten_median'],
            marker='s', linewidth=2.5, markersize=8, color=COLORS['fog_medium'],
            label='Median Intensity Ratio')
    
    # Optionally show std as error bars or shaded region
    if 'intensity_atten_std' in df_agg.columns:
        ax.fill_between(df_agg['visibility'],
                        df_agg['intensity_atten_mean'] - df_agg['intensity_atten_std'],
                        df_agg['intensity_atten_mean'] + df_agg['intensity_atten_std'],
                        alpha=0.2, color=COLORS['intensity'], label='±1 Std Dev')
    
    seq_label = f"Seq {'_'.join(map(str, sequence_filter))}" if sequence_filter else "All Sequences"
    ax.set_xlabel('Visibility (m)', fontweight='bold')
    ax.set_ylabel('Intensity Ratio (fog/clear)', fontweight='bold')
    ax.set_title(f'Intensity Attenuation vs Visibility ({seq_label})', fontweight='bold', pad=15)
    ax.legend(loc='best', frameon=True, shadow=True)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    
    seq_file_label = f"_seq{'_'.join(map(str, sequence_filter))}" if sequence_filter else "_all"
    output_file = output_dir / f'intensity_vs_visibility{seq_file_label}.{save_format}'
    plt.savefig(output_file, dpi=dpi, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()


# ============================================================================
# F. MINIMAL REPORTING SET (FOR PUBLICATIONS)
# ============================================================================

def generate_minimal_report_plots(
    pc_csv: Path,
    distance_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    key_visibilities: List[float] = KEY_VISIBILITIES,
    save_format: str = 'pdf',
    dpi: int = 300,
):
    """
    Generate a minimal set of publication-ready plots.
    
    Includes:
    - Individual metrics vs visibility (3 plots: deletion, backscatter, modification)
    - Metrics vs distance for key visibilities (combined plot)
    - Effective range vs visibility (1 plot)
    
    This provides the essential figures for a paper submission.
    
    Args:
        pc_csv: Path to point_cloud_metrics CSV
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plots
        visibility_filter: Optional visibility filter
        sequence_filter: Optional sequence(s)
        key_visibilities: Key visibilities to show
        save_format: Output format (recommend 'pdf' for publications)
        dpi: Resolution
    """
    print("\n" + "="*80)
    print("GENERATING MINIMAL REPORTING SET (PUBLICATION-READY)")
    print("="*80 + "\n")
    
    # 1. Individual metrics vs visibility
    print("[1/3] Generating individual metric vs visibility plots...")
    plot_individual_metric_vs_visibility(
        pc_csv, output_dir, visibility_filter, sequence_filter,
        save_format=save_format, dpi=dpi
    )
    
    # 2. Combined distance analysis
    print("\n[2/3] Generating combined distance analysis plot...")
    plot_combined_distance_analysis(
        distance_csv, output_dir, visibility_filter, sequence_filter,
        key_visibilities=key_visibilities, save_format=save_format, dpi=dpi
    )
    
    # 3. Effective range
    print("\n[3/3] Generating effective range plot...")
    plot_effective_range_vs_visibility(
        distance_csv, output_dir, visibility_filter, sequence_filter,
        percentile=95.0, save_format=save_format, dpi=dpi
    )
    
    print("\n" + "="*80)
    print("MINIMAL REPORT SET COMPLETE")
    print("="*80 + "\n")


# ============================================================================
# COMPREHENSIVE PLOTTING SUITE
# ============================================================================

def generate_comprehensive_plots(
    pc_csv: Path,
    distance_csv: Path,
    output_dir: Path,
    visibility_filter: Optional[List[float]] = None,
    sequence_filter: Optional[Union[str, List[str]]] = None,
    key_visibilities: List[float] = KEY_VISIBILITIES,
    save_format: str = 'png',
    dpi: int = 300,
):
    """
    Generate all plot groups (A through F).
    
    This is the master function that produces the complete analysis suite.
    Use this for thorough validation and exploratory analysis.
    
    Args:
        pc_csv: Path to point_cloud_metrics CSV
        distance_csv: Path to distance_metrics CSV
        output_dir: Directory to save plots
        visibility_filter: Optional visibility filter
        sequence_filter: Optional sequence(s)
        key_visibilities: Key visibilities for detailed analysis
        save_format: Output format
        dpi: Resolution
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*80)
    print("COMPREHENSIVE PLOTTING SUITE")
    print("="*80 + "\n")
    
    # A. Visibility Severity Comparison
    print("[A] Visibility Severity Comparison")
    print("-" * 40)
    plot_all_metrics_vs_visibility(
        pc_csv, output_dir, visibility_filter, sequence_filter,
        normalize=True, save_format=save_format, dpi=dpi
    )
    plot_individual_metric_vs_visibility(
        pc_csv, output_dir, visibility_filter, sequence_filter,
        save_format=save_format, dpi=dpi
    )
    
    # B. Distance-Based Severity Analysis
    print("\n[B] Distance-Based Severity Analysis")
    print("-" * 40)
    plot_metrics_vs_distance(
        distance_csv, output_dir, visibility_filter, sequence_filter,
        key_visibilities=key_visibilities, save_format=save_format, dpi=dpi
    )
    plot_combined_distance_analysis(
        distance_csv, output_dir, visibility_filter, sequence_filter,
        key_visibilities=key_visibilities, save_format=save_format, dpi=dpi
    )
    
    # C. Binned Distance Statistics (Detailed View)
    print("\n[C] Binned Distance Statistics (Detailed View)")
    print("-" * 40)
    for vis in key_visibilities:
        plot_distance_statistics_detailed(
            distance_csv, output_dir, vis, sequence_filter,
            show_variance=True, save_format=save_format, dpi=dpi
        )
    
    # D. Range Reduction Effects
    print("\n[D] Range Reduction Effects")
    print("-" * 40)
    plot_effective_range_vs_visibility(
        distance_csv, output_dir, visibility_filter, sequence_filter,
        percentile=95.0, save_format=save_format, dpi=dpi
    )
    plot_distance_distribution_cdf(
        distance_csv, output_dir, key_visibilities, sequence_filter,
        save_format=save_format, dpi=dpi
    )
    
    # E. Intensity–Geometry Coupling
    print("\n[E] Intensity–Geometry Coupling")
    print("-" * 40)
    plot_intensity_vs_visibility(
        pc_csv, output_dir, visibility_filter, sequence_filter,
        save_format=save_format, dpi=dpi
    )
    
    print("\n" + "="*80)
    print(f"ALL PLOTS SAVED TO: {output_dir}")
    print("="*80 + "\n")


# ============================================================================
# COMMAND-LINE INTERFACE
# ============================================================================

def main():
    """Command-line interface for comprehensive plotting."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Comprehensive plotting module for LiDAR fog degradation analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate all plots
  python plot_metrics_comprehensive.py \\
      --pc_csv results/point_cloud_metrics_run1.csv \\
      --distance_csv results/distance_metrics_run1.csv \\
      --output_dir results/plots/run1 \\
      --mode comprehensive
  
  # Generate minimal report set (publication-ready)
  python plot_metrics_comprehensive.py \\
      --pc_csv results/point_cloud_metrics_run1.csv \\
      --distance_csv results/distance_metrics_run1.csv \\
      --output_dir results/plots/paper \\
      --mode minimal \\
      --format pdf \\
      --dpi 600
  
  # Filter by visibility and sequence
  python plot_metrics_comprehensive.py \\
      --pc_csv results/point_cloud_metrics_run1.csv \\
      --distance_csv results/distance_metrics_run1.csv \\
      --output_dir results/plots/filtered \\
      --visibilities 30 80 130 230 \\
      --sequences 03 07
        """
    )
    
    parser.add_argument(
        '--pc_csv', type=Path, required=True,
        help='Path to point_cloud_metrics CSV file'
    )
    parser.add_argument(
        '--distance_csv', type=Path, required=True,
        help='Path to distance_metrics CSV file'
    )
    parser.add_argument(
        '--output_dir', type=Path, required=True,
        help='Output directory for plots'
    )
    parser.add_argument(
        '--mode', choices=['comprehensive', 'minimal', 'custom'],
        default='comprehensive',
        help='Plotting mode: comprehensive (all plots), minimal (publication set), or custom'
    )
    parser.add_argument(
        '--visibilities', type=float, nargs='+',
        help='Filter by specific visibility values (e.g., 30 80 130)'
    )
    parser.add_argument(
        '--sequences', type=str, nargs='+',
        help='Filter by specific sequences (e.g., 03 07)'
    )
    parser.add_argument(
        '--key_visibilities', type=float, nargs='+',
        default=KEY_VISIBILITIES,
        help=f'Key visibilities for detailed comparison (default: {KEY_VISIBILITIES})'
    )
    parser.add_argument(
        '--format', dest='save_format', choices=['png', 'pdf', 'svg'],
        default='png',
        help='Output format (default: png)'
    )
    parser.add_argument(
        '--dpi', type=int, default=300,
        help='Resolution in DPI (default: 300)'
    )
    
    args = parser.parse_args()
    
    # Validate input files
    if not args.pc_csv.exists():
        print(f"Error: Point cloud metrics CSV not found: {args.pc_csv}")
        return 1
    
    if not args.distance_csv.exists():
        print(f"Error: Distance metrics CSV not found: {args.distance_csv}")
        return 1
    
    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run plotting based on mode
    if args.mode == 'comprehensive':
        generate_comprehensive_plots(
            args.pc_csv,
            args.distance_csv,
            args.output_dir,
            visibility_filter=args.visibilities,
            sequence_filter=args.sequences,
            key_visibilities=args.key_visibilities,
            save_format=args.save_format,
            dpi=args.dpi
        )
    
    elif args.mode == 'minimal':
        generate_minimal_report_plots(
            args.pc_csv,
            args.distance_csv,
            args.output_dir,
            visibility_filter=args.visibilities,
            sequence_filter=args.sequences,
            key_visibilities=args.key_visibilities,
            save_format=args.save_format,
            dpi=args.dpi
        )
    
    elif args.mode == 'custom':
        print("Custom mode: use individual plotting functions as needed")
        print("Import this module and call specific plot_* functions")
        return 0
    
    return 0


if __name__ == '__main__':
    exit(main())
