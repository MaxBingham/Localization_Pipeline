"""
Fog metrics computation for real vs simulated data comparison.
"""

from typing import List, Dict, Tuple
import numpy as np
from scipy import stats as scipy_stats


def compute_range_binned_counts(frames: List[Dict], range_bins: np.ndarray) -> Tuple[np.ndarray, int]:
    """
    Compute mean point count per range bin across all frames.
    
    :param frames: List of frame dicts with xyz data
    :param range_bins: Range bin edges
    :return: (mean_counts, total_frames)
    """
    n_bins = len(range_bins) - 1
    bin_counts = np.zeros(n_bins, dtype=np.float64)
    
    for frame in frames:
        xyz = frame['xyz']
        ranges = np.linalg.norm(xyz, axis=1)
        
        # Bin indices (digitize returns 1-indexed, subtract 1)
        bin_indices = np.digitize(ranges, range_bins) - 1
        
        for bin_idx in range(n_bins):
            bin_counts[bin_idx] += np.sum(bin_indices == bin_idx)
    
    n_frames = len(frames)
    mean_counts = bin_counts / n_frames if n_frames > 0 else bin_counts
    
    return mean_counts, n_frames


def compute_fog_metrics(
    clean_frames: List[Dict],
    fog_frames: List[Dict],
    range_bins: np.ndarray
) -> Dict:
    """
    Compute deletion-focused metrics comparing fog to clean baseline.
    
    :param clean_frames: List of clean weather frames
    :param fog_frames: List of foggy weather frames
    :param range_bins: Range bin edges
    :return: Dict with per-bin metrics
    """
    n_bins = len(range_bins) - 1
    
    # Aggregate baselines (mean over all frames)
    mean_clean_counts, n_clean = compute_range_binned_counts(clean_frames, range_bins)
    mean_fog_counts, n_fog = compute_range_binned_counts(fog_frames, range_bins)
    
    # Avoid division by zero
    survival_prob = np.divide(
        mean_fog_counts,
        mean_clean_counts,
        out=np.ones_like(mean_fog_counts),
        where=mean_clean_counts > 0
    )
    survival_prob = np.clip(survival_prob, 0.0, 1.0)
    
    deletion_prob = 1.0 - survival_prob
    deleted_counts = mean_clean_counts - mean_fog_counts
    
    metrics = {
        'range_bin_start': range_bins[:-1],
        'range_bin_end': range_bins[1:],
        'range_center': (range_bins[:-1] + range_bins[1:]) / 2,
        'mean_clean_count': mean_clean_counts,
        'mean_fog_count': mean_fog_counts,
        'survival_prob': survival_prob,
        'deletion_prob': deletion_prob,
        'deleted_count': deleted_counts,
        'n_clean_frames': n_clean,
        'n_fog_frames': n_fog,
    }
    
    return metrics


def fit_extinction_coefficient(
    survival_prob: np.ndarray,
    range_centers: np.ndarray,
    valid_range: Tuple[float, float] = (10.0, 80.0)
) -> Dict:
    """
    Fit global extinction coefficient β using Beer-Lambert model: S(r) = exp(-β * r)
    
    :param survival_prob: Survival probability per range bin
    :param range_centers: Range bin centers
    :param valid_range: (min, max) range for fitting
    :return: Dict with beta, r_squared, residuals
    """
    # Filter valid range
    mask = (range_centers >= valid_range[0]) & (range_centers <= valid_range[1])
    mask &= (survival_prob > 0)  # log requires positive values
    
    if np.sum(mask) < 3:
        return {'beta': np.nan, 'r_squared': np.nan, 'residuals': np.nan}
    
    r_valid = range_centers[mask]
    s_valid = survival_prob[mask]
    
    # Log-linear fit: log(S) = -β * r
    log_s = np.log(s_valid)
    
    # Linear regression
    slope, intercept, r_value, p_value, std_err = scipy_stats.linregress(r_valid, log_s)
    
    beta = -slope  # β is negative slope
    r_squared = r_value ** 2
    
    # Compute residuals
    log_s_pred = slope * r_valid + intercept
    residuals = np.sqrt(np.mean((log_s - log_s_pred) ** 2))
    
    return {
        'beta': float(beta),
        'r_squared': float(r_squared),
        'residuals': float(residuals)
    }


def compute_curve_similarity(
    real_survival: np.ndarray,
    sim_survival: np.ndarray,
    range_bins: np.ndarray
) -> Dict:
    """
    Compute continuous curve similarity metrics between real and simulated survival curves.
    
    :param real_survival: Real survival probability curve
    :param sim_survival: Simulated survival probability curve
    :param range_bins: Range bin edges
    :return: Dict with RMSE, MAE, correlation, integrated_error
    """
    # Filter out invalid bins (both must be valid)
    valid_mask = (real_survival >= 0) & (sim_survival >= 0) & np.isfinite(real_survival) & np.isfinite(sim_survival)
    
    if np.sum(valid_mask) < 2:
        return {
            'rmse': np.nan,
            'mae': np.nan,
            'correlation': np.nan,
            'integrated_error': np.nan
        }
    
    real_valid = real_survival[valid_mask]
    sim_valid = sim_survival[valid_mask]
    bin_widths = np.diff(range_bins)[valid_mask]
    
    # RMSE
    rmse = np.sqrt(np.mean((real_valid - sim_valid) ** 2))
    
    # MAE
    mae = np.mean(np.abs(real_valid - sim_valid))
    
    # Pearson correlation
    if len(real_valid) > 1 and np.std(real_valid) > 0 and np.std(sim_valid) > 0:
        correlation = np.corrcoef(real_valid, sim_valid)[0, 1]
    else:
        correlation = np.nan
    
    # Integrated absolute error (weighted by bin width)
    integrated_error = np.sum(np.abs(real_valid - sim_valid) * bin_widths)
    
    return {
        'rmse': float(rmse),
        'mae': float(mae),
        'correlation': float(correlation),
        'integrated_error': float(integrated_error)
    }
