"""
CLI interface for real fog validation against simulated fog.
"""

import argparse
from pathlib import Path


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Validate real fog MCAP data against simulated fog metrics"
    )
    
    parser.add_argument(
        '--clean-mcap-dir',
        type=str,
        required=True,
        help='Directory containing clean (fog-free) MCAP files'
    )
    
    parser.add_argument(
        '--fog-mcap-dir',
        type=str,
        required=True,
        help='Directory containing fog MCAP files'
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
    args.clean_mcap_dir = Path(args.clean_mcap_dir)
    args.fog_mcap_dir = Path(args.fog_mcap_dir)
    args.sim_csv = Path(args.sim_csv)
    args.output_dir = Path(args.output_dir)
    
    # Validate paths
    if not args.clean_mcap_dir.exists():
        raise ValueError(f"Clean MCAP directory not found: {args.clean_mcap_dir}")
    
    if not args.fog_mcap_dir.exists():
        raise ValueError(f"Fog MCAP directory not found: {args.fog_mcap_dir}")
    
    if not args.sim_csv.exists():
        raise ValueError(f"Simulation CSV not found: {args.sim_csv}")
    
    return args
