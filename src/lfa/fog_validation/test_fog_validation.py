#!/usr/bin/env python3
"""
Test script for real fog validation using only foggy MCAP recordings.

This approach compares observed foggy data against simulated fog metrics
to validate if the simulation matches real-world observations.

Usage:
    python -m lfa.fog_validation.test_fog_validation \
        --fog-mcap-dir /path/to/fog/mcap \
        --sim-csv /path/to/simulation/metrics.csv \
        --output-dir ./validation_results
"""

import sys
from pathlib import Path

# Add src to path for relative imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import argparse
from typing import Dict

import numpy as np

from lfa.fog_validation.mcap_loader import load_directory
from lfa.fog_validation.fog_metrics import (
    compute_range_binned_counts,
    fit_extinction_coefficient,
    compute_curve_similarity
)
from lfa.fog_validation.fog_io import export_metrics_csv, export_summary_csv, load_simulation_csv
from lfa.fog_validation.validation_cli import parse_args


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Validate foggy MCAP data against simulated fog metrics"
    )
    
    parser.add_argument(
        '--fog-mcap-dir',
        type=str,
        required=True,
        help='Directory containing foggy MCAP files'
    )
    
    parser.add_argument(
        '--sim-csv',
        type=str,
        required=True,
        help='Path to simulation metrics CSV for comparison'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='./validation_results',
        help='Output directory for results (default: ./validation_results)'
    )
    
    parser.add_argument(
        '--range-min',
        type=float,
        default=0.0,
        help='Minimum range for analysis in meters (default: 0.0)'
    )
    
    parser.add_argument(
        '--range-max',
        type=float,
        default=150.0,
        help='Maximum range for analysis in meters (default: 150.0)'
    )
    
    parser.add_argument(
        '--range-step',
        type=float,
        default=10.0,
        help='Range bin size in meters (default: 10.0)'
    )
    
    parser.add_argument(
        '--fit-range-min',
        type=float,
        default=10.0,
        help='Minimum range for extinction fitting in meters (default: 10.0)'
    )
    
    parser.add_argument(
        '--fit-range-max',
        type=float,
        default=80.0,
        help='Maximum range for extinction fitting in meters (default: 80.0)'
    )
    
    parser.add_argument(
        '--topic',
        type=str,
        default='/velodyne_points',
        help='MCAP topic name (default: /velodyne_points)'
    )
    
    args = parser.parse_args()
    
    # Convert paths
    args.fog_mcap_dir = Path(args.fog_mcap_dir)
    args.sim_csv = Path(args.sim_csv)
    args.output_dir = Path(args.output_dir)
    
    # Validate paths
    if not args.fog_mcap_dir.exists():
        raise ValueError(f"Fog MCAP directory not found: {args.fog_mcap_dir}")
    
    if not args.sim_csv.exists():
        raise ValueError(f"Simulation CSV not found: {args.sim_csv}")
    
    return args


def run_validation(args):
    """Run one-way validation: compare observed foggy data against simulation."""
    
    print("\n" + "="*70)
    print("REAL FOG VALIDATION (FOGGY DATA VS SIMULATION)")
    print("="*70)
    
    # Create output directory
    args.output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load foggy MCAP data
    print(f"\n[1/4] Loading foggy MCAP files from {args.fog_mcap_dir}...")
    fog_frames_raw = load_directory(args.fog_mcap_dir, topic_name=args.topic)
    
    if not fog_frames_raw:
        raise ValueError("No frames loaded from foggy MCAP directory")
    
    # Extract xyz data from frame dicts
    fog_frames = [frame['xyz'] for frame in fog_frames_raw]
    
    print(f"      Loaded {len(fog_frames)} frames")
    
    # Create range bins
    range_bins = np.arange(args.range_min, args.range_max + args.range_step, args.range_step)
    range_centers = (range_bins[:-1] + range_bins[1:]) / 2.0
    
    print(f"\n[2/4] Computing range-binned metrics ({len(range_centers)} bins)...")
    fog_counts = compute_range_binned_counts(fog_frames, range_bins)
    
    print(f"      Range: {args.range_min}-{args.range_max}m in {args.range_step}m steps")
    print(f"      Mean points per bin: {fog_counts.mean():.1f}")
    print(f"      Min-Max: {fog_counts.min():.1f} - {fog_counts.max():.1f}")
    
    # Compute survival probability (fog_counts / max_counts in dataset)
    # Use max count as proxy for "clean" baseline
    max_counts = np.maximum(fog_counts, 1.0)  # Avoid division by zero
    survival_prob_obs = fog_counts / max_counts
    
    print(f"\n[3/4] Fitting extinction coefficient...")
    beta_obs = fit_extinction_coefficient(
        range_centers,
        survival_prob_obs,
        fit_range=(args.fit_range_min, args.fit_range_max)
    )
    print(f"      β (observed) = {beta_obs['beta']:.6f}")
    print(f"      R² (observed) = {beta_obs['r_squared']:.6f}")
    
    # Load simulation metrics
    print(f"\n[4/4] Loading simulation CSV and comparing...")
    sim_metrics = load_simulation_csv(args.sim_csv)
    
    # Interpolate simulation data to match observation bins if needed
    if len(sim_metrics['range_center']) != len(range_centers):
        print(f"      Interpolating simulation data ({len(sim_metrics['range_center'])} bins → {len(range_centers)} bins)")
        survival_sim = np.interp(
            range_centers,
            sim_metrics['range_center'],
            sim_metrics['survival_prob'],
            left=sim_metrics['survival_prob'][0],
            right=sim_metrics['survival_prob'][-1]
        )
    else:
        survival_sim = sim_metrics['survival_prob']
    
    # Fit extinction coefficient to simulation
    try:
        beta_sim = fit_extinction_coefficient(
            range_centers,
            survival_sim,
            fit_range=(args.fit_range_min, args.fit_range_max)
        )
        print(f"      β (simulated) = {beta_sim['beta']:.6f}")
        print(f"      R² (simulated) = {beta_sim['r_squared']:.6f}")
    except ValueError as e:
        print(f"      Warning: Could not fit simulation - {e}")
        beta_sim = {'beta': np.nan, 'r_squared': np.nan}
    
    # Compare curves
    curve_similarity = compute_curve_similarity(
        survival_prob_obs,
        survival_sim,
        range_centers,
        compare_range=(args.fit_range_min, args.fit_range_max)
    )
    
    print(f"\n      Curve Similarity Metrics:")
    print(f"      RMSE:             {curve_similarity['rmse']:.6f}")
    print(f"      MAE:              {curve_similarity['mae']:.6f}")
    print(f"      Correlation:      {curve_similarity['correlation']:.6f}")
    print(f"      Integrated Error: {curve_similarity['integrated_error']:.6f}")
    
    # Export results
    print(f"\n[Export] Writing results to {args.output_dir}...")
    
    # Export per-bin metrics
    metrics_data = {
        'range_bin_start': range_bins[:-1],
        'range_bin_end': range_bins[1:],
        'range_center': range_centers,
        'mean_clean_count': max_counts,  # Placeholder (using max as reference)
        'mean_fog_count': fog_counts,
        'survival_prob': survival_prob_obs,
        'deletion_prob': 1.0 - survival_prob_obs,
        'deleted_count': max_counts - fog_counts
    }
    export_metrics_csv(metrics_data, args.output_dir / 'metrics.csv')
    
    # Export summary
    export_summary_csv(
        beta_obs,
        beta_sim,
        curve_similarity,
        args.output_dir / 'summary.csv'
    )
    
    # Print interpretation
    print_interpretation(beta_obs, beta_sim, curve_similarity)


def print_interpretation(beta_obs: Dict, beta_sim: Dict, similarity: Dict):
    """Print human-readable interpretation of results."""
    print("\n" + "="*70)
    print("INTERPRETATION")
    print("="*70)
    
    # Beta comparison
    if not np.isnan(beta_sim['beta']):
        beta_diff = abs(beta_obs['beta'] - beta_sim['beta'])
        beta_pct = (beta_diff / beta_sim['beta']) * 100 if beta_sim['beta'] != 0 else 0
        print(f"\n[Extinction Coefficient]")
        print(f"  Observed: {beta_obs['beta']:.6f} (R² = {beta_obs['r_squared']:.6f})")
        print(f"  Simulated: {beta_sim['beta']:.6f} (R² = {beta_sim['r_squared']:.6f})")
        print(f"  Difference: {beta_diff:.6f} ({beta_pct:.1f}%)")
        
        if beta_pct < 10:
            print(f"  ✓ Excellent match - simulation accurately models real extinction")
        elif beta_pct < 25:
            print(f"  ✓ Good match - simulation is reasonably accurate")
        elif beta_pct < 50:
            print(f"  ~ Moderate match - simulation captures general trend but differs in magnitude")
        else:
            print(f"  ✗ Poor match - simulation significantly differs from observations")
    
    # Correlation
    print(f"\n[Curve Similarity]")
    print(f"  Correlation: {similarity['correlation']:.6f}")
    
    if similarity['correlation'] > 0.95:
        print(f"  ✓ Excellent - curves follow nearly identical trends")
    elif similarity['correlation'] > 0.85:
        print(f"  ✓ Good - curves follow similar trends")
    elif similarity['correlation'] > 0.70:
        print(f"  ~ Moderate - trends are somewhat correlated")
    else:
        print(f"  ✗ Poor - curves diverge significantly")
    
    # RMSE
    print(f"\n[Absolute Error]")
    print(f"  RMSE: {similarity['rmse']:.6f}")
    print(f"  MAE:  {similarity['mae']:.6f}")
    
    if similarity['rmse'] < 0.05:
        print(f"  ✓ Excellent - curves stay very close")
    elif similarity['rmse'] < 0.10:
        print(f"  ✓ Good - curves are reasonably close")
    elif similarity['rmse'] < 0.20:
        print(f"  ~ Moderate - noticeable differences in some ranges")
    else:
        print(f"  ✗ Poor - significant deviations across ranges")
    
    print("\n" + "="*70)


if __name__ == '__main__':
    args = parse_args()
    run_validation(args)
