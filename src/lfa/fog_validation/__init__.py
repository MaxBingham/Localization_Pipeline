"""
Real fog validation package for comparing MCAP-recorded fog data against simulated metrics.
"""

from .mcap_loader import load_mcap_frames, load_directory
from .fog_metrics import (
    compute_range_binned_counts,
    compute_fog_metrics,
    fit_extinction_coefficient,
    compute_curve_similarity
)
from .fog_io import export_metrics_csv, export_summary_csv, load_simulation_csv

__all__ = [
    'load_mcap_frames',
    'load_directory',
    'compute_range_binned_counts',
    'compute_fog_metrics',
    'fit_extinction_coefficient',
    'compute_curve_similarity',
    'export_metrics_csv',
    'export_summary_csv',
    'load_simulation_csv',
]
