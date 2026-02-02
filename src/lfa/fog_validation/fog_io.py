"""
CSV export utilities for fog validation metrics.
"""

import csv
from pathlib import Path
from typing import Dict


def export_metrics_csv(metrics: Dict, output_path: Path):
    """
    Export per-bin metrics to CSV.
    
    :param metrics: Dict with range-binned metrics
    :param output_path: Output CSV path
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    n_bins = len(metrics['range_bin_start'])
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'range_bin_start',
            'range_bin_end',
            'range_center',
            'mean_clean_count',
            'mean_fog_count',
            'survival_prob',
            'deletion_prob',
            'deleted_count'
        ])
        
        for i in range(n_bins):
            writer.writerow([
                f"{metrics['range_bin_start'][i]:.1f}",
                f"{metrics['range_bin_end'][i]:.1f}",
                f"{metrics['range_center'][i]:.1f}",
                f"{metrics['mean_clean_count'][i]:.2f}",
                f"{metrics['mean_fog_count'][i]:.2f}",
                f"{metrics['survival_prob'][i]:.6f}",
                f"{metrics['deletion_prob'][i]:.6f}",
                f"{metrics['deleted_count'][i]:.2f}"
            ])
    
    print(f"Exported metrics to {output_path}")


def export_summary_csv(
    beta_real: Dict,
    beta_sim: Dict,
    curve_similarity: Dict,
    output_path: Path
):
    """
    Export summary comparison to CSV.
    
    :param beta_real: Real data extinction fit results
    :param beta_sim: Simulation extinction fit results
    :param curve_similarity: Curve similarity metrics
    :param output_path: Output CSV path
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'beta_real',
            'beta_sim',
            'r_squared_real',
            'r_squared_sim',
            'rmse_survival',
            'mae_survival',
            'correlation_survival',
            'integrated_error'
        ])
        
        writer.writerow([
            f"{beta_real['beta']:.6f}",
            f"{beta_sim['beta']:.6f}",
            f"{beta_real['r_squared']:.6f}",
            f"{beta_sim['r_squared']:.6f}",
            f"{curve_similarity['rmse']:.6f}",
            f"{curve_similarity['mae']:.6f}",
            f"{curve_similarity['correlation']:.6f}",
            f"{curve_similarity['integrated_error']:.6f}"
        ])
    
    print(f"Exported summary to {output_path}")


def load_simulation_csv(sim_csv_path: Path) -> Dict:
    """
    Load simulation metrics CSV for comparison.
    Supports multiple formats: custom format and LFL runner format with survival_curve arrays.
    
    :param sim_csv_path: Path to simulation CSV
    :return: Dict with survival_prob and range_center arrays
    """
    import ast
    
    metrics = {
        'survival_prob': [],
        'range_center': []
    }
    
    with open(sim_csv_path, 'r') as f:
        reader = csv.DictReader(f)
        first_row = True
        
        for row in reader:
            # Try to handle LFL runner format (with survival_curve as stringified array)
            if 'survival_curve' in row:
                try:
                    survival_curve_str = row['survival_curve']
                    # Parse the stringified list
                    survival_curve = ast.literal_eval(survival_curve_str)
                    # Filter out inf values
                    survival_curve = [s for s in survival_curve if np.isfinite(s)]
                    
                    if survival_curve:
                        # Use mean survival as aggregate
                        mean_survival = np.mean(survival_curve)
                        metrics['survival_prob'].append(mean_survival)
                        
                        # Use scan index or row position as pseudo-range
                        range_val = float(row.get('scan_idx', len(metrics['survival_prob']) - 1))
                        metrics['range_center'].append(range_val)
                except (ValueError, SyntaxError):
                    pass  # Skip malformed rows
            else:
                # Try custom format with explicit columns
                survival = None
                for col_name in ['survival_prob', 'survival_probability', 'deleted_percent']:
                    if col_name in row:
                        if col_name == 'deleted_percent':
                            survival = 1.0 - (float(row[col_name]) / 100.0)
                        else:
                            survival = float(row[col_name])
                        break
                
                if survival is None:
                    if first_row:
                        raise ValueError(f"Could not find survival probability column in {sim_csv_path}")
                    continue
                
                metrics['survival_prob'].append(survival)
                
                range_val = None
                for col_name in ['range_center', 'distance_center', 'range']:
                    if col_name in row:
                        range_val = float(row[col_name])
                        break
                
                if range_val is None:
                    range_val = float(row.get('scan_idx', len(metrics['survival_prob']) - 1))
                
                metrics['range_center'].append(range_val)
            
            first_row = False
    
    return {k: np.array(v) for k, v in metrics.items()}
