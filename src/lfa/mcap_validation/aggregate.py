"""
Distributional statistics over full sequences.
"""

from typing import List, Dict, Tuple
import numpy as np
from scipy import stats as scipy_stats


def compute_range_binned_statistics(
    clean_frames: List[Dict],
    synth_frames: List[Dict],
    real_frames: List[Dict],
    range_bins: np.ndarray = None
) -> Dict:
    """
    Compute deletion and intensity statistics binned by range.
    
    Args:
        clean_frames, synth_frames, real_frames: Frame lists
        range_bins: Distance bin edges (default: 0, 10, 20, ..., 100)
    
    Returns:
        dict with per-bin statistics
    """
    if range_bins is None:
        range_bins = np.arange(0, 101, 10)
    
    n_bins = len(range_bins) - 1
    
    # Accumulate counts per bin
    clean_counts = np.zeros(n_bins, dtype=np.float64)
    synth_counts = np.zeros(n_bins, dtype=np.float64)
    real_counts = np.zeros(n_bins, dtype=np.float64)
    
    # Accumulate intensity sums for ratio computation
    clean_intensity_sum = np.zeros(n_bins, dtype=np.float64)
    synth_intensity_sum = np.zeros(n_bins, dtype=np.float64)
    real_intensity_sum = np.zeros(n_bins, dtype=np.float64)
    
    # Process clean frames
    for frame in clean_frames:
        xyz = frame['xyz']
        intensity = frame['intensity']
        ranges = np.linalg.norm(xyz, axis=1)
        
        bin_indices = np.digitize(ranges, range_bins) - 1
        bin_indices = np.clip(bin_indices, 0, n_bins - 1)
        
        for i in range(n_bins):
            mask = bin_indices == i
            clean_counts[i] += mask.sum()
            clean_intensity_sum[i] += intensity[mask].sum()
    
    # Process synthetic frames
    for frame in synth_frames:
        xyz = frame['xyz']
        intensity = frame['intensity']
        ranges = np.linalg.norm(xyz, axis=1)
        
        bin_indices = np.digitize(ranges, range_bins) - 1
        bin_indices = np.clip(bin_indices, 0, n_bins - 1)
        
        for i in range(n_bins):
            mask = bin_indices == i
            synth_counts[i] += mask.sum()
            synth_intensity_sum[i] += intensity[mask].sum()
    
    # Process real fog frames
    for frame in real_frames:
        xyz = frame['xyz']
        intensity = frame['intensity']
        ranges = np.linalg.norm(xyz, axis=1)
        
        bin_indices = np.digitize(ranges, range_bins) - 1
        bin_indices = np.clip(bin_indices, 0, n_bins - 1)
        
        for i in range(n_bins):
            mask = bin_indices == i
            real_counts[i] += mask.sum()
            real_intensity_sum[i] += intensity[mask].sum()
    
    # Compute average counts per frame
    clean_counts /= len(clean_frames)
    synth_counts /= len(synth_frames)
    real_counts /= len(real_frames)
    
    # Compute survival probabilities
    synth_survival = np.divide(synth_counts, clean_counts, 
                               out=np.ones_like(synth_counts), 
                               where=clean_counts > 0)
    real_survival = np.divide(real_counts, clean_counts,
                              out=np.ones_like(real_counts),
                              where=clean_counts > 0)
    
    synth_survival = np.clip(synth_survival, 0, 1)
    real_survival = np.clip(real_survival, 0, 1)
    
    # Compute intensity ratios (I_fog / I_clean)
    clean_intensity_mean = clean_intensity_sum / (clean_counts * len(clean_frames) + 1e-9)
    synth_intensity_mean = synth_intensity_sum / (synth_counts * len(synth_frames) + 1e-9)
    real_intensity_mean = real_intensity_sum / (real_counts * len(real_frames) + 1e-9)
    
    synth_intensity_ratio = synth_intensity_mean / (clean_intensity_mean + 1e-9)
    real_intensity_ratio = real_intensity_mean / (clean_intensity_mean + 1e-9)
    
    return {
        'range_bins': range_bins,
        'range_centers': (range_bins[:-1] + range_bins[1:]) / 2,
        'clean_counts': clean_counts,
        'synth_counts': synth_counts,
        'real_counts': real_counts,
        'synth_survival': synth_survival,
        'real_survival': real_survival,
        'synth_deletion': 1 - synth_survival,
        'real_deletion': 1 - real_survival,
        'clean_intensity_mean': clean_intensity_mean,
        'synth_intensity_mean': synth_intensity_mean,
        'real_intensity_mean': real_intensity_mean,
        'synth_intensity_ratio': synth_intensity_ratio,
        'real_intensity_ratio': real_intensity_ratio,
    }


def fit_extinction_coefficient(survival_prob: np.ndarray, range_centers: np.ndarray,
                               valid_range: Tuple[float, float] = (10.0, 80.0)) -> Dict:
    """
    Fit extinction coefficient β using Beer-Lambert model: S(r) = exp(-β * r)
    
    Args:
        survival_prob: Survival probability per range bin
        range_centers: Range bin centers
        valid_range: (min, max) range for fitting
    
    Returns:
        dict with beta, r_squared
    """
    mask = (range_centers >= valid_range[0]) & (range_centers <= valid_range[1])
    mask &= (survival_prob > 0)
    
    if np.sum(mask) < 3:
        return {'beta': np.nan, 'r_squared': np.nan}
    
    r_valid = range_centers[mask]
    s_valid = survival_prob[mask]
    
    # Log-linear fit: log(S) = -β * r
    log_s = np.log(s_valid)
    
    slope, intercept, r_value, _, _ = scipy_stats.linregress(r_valid, log_s)
    
    beta = -slope
    r_squared = r_value ** 2
    
    return {
        'beta': float(beta),
        'r_squared': float(r_squared)
    }


def compute_curve_similarity(real_survival: np.ndarray, synth_survival: np.ndarray) -> Dict:
    """
    Compare survival curves.
    
    Returns:
        dict with rmse, mae, correlation
    """
    valid_mask = (real_survival >= 0) & (synth_survival >= 0) & \
                 np.isfinite(real_survival) & np.isfinite(synth_survival)
    
    if np.sum(valid_mask) < 2:
        return {'survival_rmse': np.nan, 'survival_mae': np.nan, 'survival_correlation': np.nan}
    
    real_valid = real_survival[valid_mask]
    synth_valid = synth_survival[valid_mask]
    
    rmse = np.sqrt(np.mean((real_valid - synth_valid) ** 2))
    mae = np.mean(np.abs(real_valid - synth_valid))
    
    if len(real_valid) > 1 and np.std(real_valid) > 0 and np.std(synth_valid) > 0:
        correlation = np.corrcoef(real_valid, synth_valid)[0, 1]
    else:
        correlation = np.nan
    
    return {
        'survival_rmse': float(rmse),
        'survival_mae': float(mae),
        'survival_correlation': float(correlation)
    }
