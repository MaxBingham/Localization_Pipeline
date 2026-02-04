"""
Main CLI entry point for MCAP validation pipeline.
"""

import argparse
from pathlib import Path
from datetime import datetime
import csv
import numpy as np

from .loader import McapLoader
from .simulator import apply_fog_to_frames
from .keyframes import load_keyframes
from .metrics import (
    compute_chamfer_distance,
    compute_hausdorff_distance,
    compute_intensity_metrics,
    normalize_intensity_median
)
from .aggregate import (
    compute_range_binned_statistics,
    fit_extinction_coefficient,
    compute_curve_similarity
)
from .sanity import generate_overlay_visualization


def save_mcap_output(frames: list, output_path: Path, topic_name: str, reference_mcap: Path):
    """
    Save synthetic fog frames to MCAP file.
    
    Note: MCAP writing requires careful version-specific handling.
    For now, we skip MCAP writing and focus on CSV metrics which are
    the primary scientific output. Geometric metrics can still be computed
    without saving the synthetic MCAP by directly using the in-memory frames.
    """
    print(f"\n⚠ MCAP writing not yet implemented in this version.")
    print(f"  Synthetic fog data exists in memory and will be used for keyframe metrics.")
    print(f"  CSV outputs contain all scientifically relevant data.\n")
    
    # Create placeholder file
    output_path.write_text("# Synthetic MCAP writing not yet implemented\n")
    print(f"✓ Placeholder created: {output_path.name}")



def main():
    parser = argparse.ArgumentParser(
        description="MCAP LiDAR Fog Validation Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Stage 1 only (distributional, no MCAP saving, no geometric metrics)
  python -m lfa.mcap_validation.cli \
      --clean data/mcap/Autobahn_Reference_Ausfahrt.mcap \
      --real_fog data/mcap/Autobahn_Foggy_Ausfahrt.mcap \
      --visibility 100 --output results/validation/autobahn_v100

  # Stage 1 + 2 (save synthetic + geometric metrics if keyframes exist)
  python -m lfa.mcap_validation.cli \
      --clean data/mcap/Autobahn_Reference_Ausfahrt.mcap \\
      --real_fog data/mcap/Autobahn_Foggy_Ausfahrt.mcap \\
      --visibility 100 --save_synthetic \\
      --keyframes keyframes.yaml --output results/validation/autobahn_v100
        """
    )
    
    parser.add_argument('--clean', type=Path, required=True, help='Clean reference MCAP')
    parser.add_argument('--real_fog', type=Path, required=True, help='Real fog MCAP')
    parser.add_argument('--visibility', type=float, required=True, help='Visibility in meters')
    parser.add_argument('--output', type=Path, required=True, help='Output directory')
    parser.add_argument('--topic', type=str, default='/sensing/lidar/concatenated/pointcloud',
                        help='LiDAR topic name')
    parser.add_argument('--fog_metric', type=str, default='distance', choices=['distance', 'chamfer'],
                        help='Fog simulation metric')
    parser.add_argument('--voxel_size', type=float, default=0.2, help='Voxel size in meters')
    parser.add_argument('--save_synthetic', action='store_true',
                        help='Save synthetic fog MCAP (required for geometric metrics)')
    parser.add_argument('--keyframes', type=Path, help='YAML file with keyframe pairs')
    
    args = parser.parse_args()
    
    # Create output directory
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = args.output / timestamp
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*70}")
    print(f"  MCAP FOG VALIDATION PIPELINE")
    print(f"{'='*70}")
    print(f"Clean MCAP:      {args.clean}")
    print(f"Real Fog MCAP:   {args.real_fog}")
    print(f"Visibility:      {args.visibility} m")
    print(f"Topic:           {args.topic}")
    print(f"Voxel size:      {args.voxel_size} m")
    print(f"Save synthetic:  {args.save_synthetic}")
    print(f"Keyframes:       {args.keyframes if args.keyframes else 'None (distributional only)'}")
    print(f"Output:          {output_dir}")
    print(f"{'='*70}\n")
    
    # ========================================================================
    # STAGE 1: DISTRIBUTIONAL COMPARISON (ALWAYS RUNS)
    # ========================================================================
    print(f"\n{'='*70}")
    print(f"  STAGE 1: DISTRIBUTIONAL COMPARISON")
    print(f"{'='*70}\n")
    
    # Load clean MCAP
    print("Loading clean reference MCAP...")
    clean_loader = McapLoader(args.clean, args.topic)
    clean_frames = clean_loader.load_all_frames()
    
    # Apply fog simulation
    synth_frames = apply_fog_to_frames(clean_frames, args.visibility, args.fog_metric)
    
    # Load real fog MCAP
    print("\nLoading real fog MCAP...")
    real_loader = McapLoader(args.real_fog, args.topic)
    real_frames = real_loader.load_all_frames()
    
    # Compute range-binned statistics
    print("\nComputing distributional statistics...")
    range_stats = compute_range_binned_statistics(clean_frames, synth_frames, real_frames)
    
    # Fit extinction coefficients
    synth_beta = fit_extinction_coefficient(range_stats['synth_survival'], range_stats['range_centers'])
    real_beta = fit_extinction_coefficient(range_stats['real_survival'], range_stats['range_centers'])
    
    # Compute curve similarity
    curve_similarity = compute_curve_similarity(range_stats['real_survival'], range_stats['synth_survival'])
    
    # Save aggregate metrics CSV
    aggregate_csv_path = output_dir / 'aggregate_metrics.csv'
    with open(aggregate_csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Metric', 'Synthetic_Fog', 'Real_Fog'])
        writer.writerow(['extinction_coefficient_beta', synth_beta['beta'], real_beta['beta']])
        writer.writerow(['beta_r_squared', synth_beta['r_squared'], real_beta['r_squared']])
        writer.writerow(['survival_curve_rmse', curve_similarity['survival_rmse'], ''])
        writer.writerow(['survival_curve_mae', curve_similarity['survival_mae'], ''])
        writer.writerow(['survival_curve_correlation', curve_similarity['survival_correlation'], ''])
    print(f"✓ Saved: {aggregate_csv_path.name}")
    
    # Save range-binned metrics CSV
    range_csv_path = output_dir / 'range_binned_metrics.csv'
    with open(range_csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Range_Min', 'Range_Max', 'Range_Center',
                        'Clean_Count', 'Synth_Count', 'Real_Count',
                        'Synth_Survival', 'Real_Survival',
                        'Synth_Deletion', 'Real_Deletion'])
        
        for i in range(len(range_stats['range_centers'])):
            writer.writerow([
                range_stats['range_bins'][i],
                range_stats['range_bins'][i+1],
                range_stats['range_centers'][i],
                range_stats['clean_counts'][i],
                range_stats['synth_counts'][i],
                range_stats['real_counts'][i],
                range_stats['synth_survival'][i],
                range_stats['real_survival'][i],
                range_stats['synth_deletion'][i],
                range_stats['real_deletion'][i],
            ])
    print(f"✓ Saved: {range_csv_path.name}")
    
    # Save intensity ratio CSV
    intensity_csv_path = output_dir / 'intensity_ratio_by_distance.csv'
    with open(intensity_csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Range_Center',
                        'Clean_Intensity_Mean', 'Synth_Intensity_Mean', 'Real_Intensity_Mean',
                        'Synth_Intensity_Ratio', 'Real_Intensity_Ratio'])
        
        for i in range(len(range_stats['range_centers'])):
            writer.writerow([
                range_stats['range_centers'][i],
                range_stats['clean_intensity_mean'][i],
                range_stats['synth_intensity_mean'][i],
                range_stats['real_intensity_mean'][i],
                range_stats['synth_intensity_ratio'][i],
                range_stats['real_intensity_ratio'][i],
            ])
    print(f"✓ Saved: {intensity_csv_path.name}")
    
    print("\n✅ STAGE 1 COMPLETE: Distributional metrics saved")
    
    # ========================================================================
    # STAGE 2: GEOMETRIC COMPARISON (CONDITIONAL)
    # ========================================================================
    if args.save_synthetic:
        print(f"\n{'='*70}")
        print(f"  STAGE 2: GEOMETRIC COMPARISON")
        print(f"{'='*70}\n")
        
        # Save synthetic MCAP
        synthetic_mcap_path = output_dir / 'synthetic_fog.mcap'
        save_mcap_output(synth_frames, synthetic_mcap_path, args.topic, args.clean)
        
        # Check for keyframes
        if args.keyframes and args.keyframes.exists():
            print("\nLoading keyframes for geometric comparison...")
            keyframes = load_keyframes(args.keyframes, len(clean_frames), len(real_frames))
            
            # Compute keyframe metrics
            keyframe_results = []
            sanity_dir = output_dir / 'sanity_overlays'
            sanity_dir.mkdir(exist_ok=True)
            
            for clean_idx, fog_idx, label in keyframes:
                print(f"\nProcessing keyframe: {label}")
                
                # Get frames
                clean_frame = clean_frames[clean_idx]
                synth_frame = synth_frames[clean_idx]  # Same index as clean
                real_frame = real_frames[fog_idx]
                
                # Compute Chamfer distance (synth vs real)
                chamfer = compute_chamfer_distance(synth_frame['xyz'], real_frame['xyz'], args.voxel_size)
                
                # Compute Hausdorff distance
                hausdorff = compute_hausdorff_distance(synth_frame['xyz'], real_frame['xyz'], args.voxel_size)
                
                # Normalize intensities and compare
                synth_intensity_norm = normalize_intensity_median(synth_frame['intensity'])
                real_intensity_norm = normalize_intensity_median(real_frame['intensity'])
                
                # For intensity comparison, we need same size - use histogram comparison via metrics
                intensity_metrics = compute_intensity_metrics(synth_intensity_norm, real_intensity_norm)
                
                keyframe_results.append({
                    'label': label,
                    'clean_idx': clean_idx,
                    'fog_idx': fog_idx,
                    **chamfer,
                    **hausdorff,
                    **intensity_metrics,
                    'synth_n_points': len(synth_frame['xyz']),
                    'real_n_points': len(real_frame['xyz'])
                })
                
                # Generate sanity check overlays
                overlay_synth = sanity_dir / f'{label}_synth_vs_clean.png'
                generate_overlay_visualization(
                    clean_frame['xyz'], synth_frame['xyz'],
                    overlay_synth,
                    f'Synthetic Fog vs Clean: {label}',
                    args.voxel_size
                )
                
                overlay_real = sanity_dir / f'{label}_real_vs_clean.png'
                generate_overlay_visualization(
                    clean_frame['xyz'], real_frame['xyz'],
                    overlay_real,
                    f'Real Fog vs Clean: {label}',
                    args.voxel_size
                )
            
            # Save keyframe metrics CSV
            keyframe_csv_path = output_dir / 'keyframe_metrics.csv'
            with open(keyframe_csv_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'label', 'clean_idx', 'fog_idx',
                    'chamfer_mean', 'chamfer_p50', 'chamfer_p95',
                    'hausdorff_max', 'hausdorff_p95',
                    'intensity_rmse', 'intensity_mae',
                    'synth_n_points', 'real_n_points'
                ])
                writer.writeheader()
                writer.writerows(keyframe_results)
            print(f"\n✓ Saved: {keyframe_csv_path.name}")
            
            print("\n✅ STAGE 2 COMPLETE: Geometric metrics and sanity checks saved")
        else:
            print("\n⚠ No keyframes.yaml provided - skipping geometric comparison")
            print("  (Only distributional metrics computed)")
    else:
        print("\n⚠ --save_synthetic not set - skipping MCAP save and geometric metrics")
        print("  (Only distributional metrics computed)")
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    print(f"\n{'='*70}")
    print(f"  ✅ VALIDATION COMPLETE")
    print(f"{'='*70}")
    print(f"Output directory: {output_dir}")
    print(f"\nFiles generated:")
    print(f"  - aggregate_metrics.csv (β, RMSE, correlation)")
    print(f"  - range_binned_metrics.csv (survival/deletion by distance)")
    print(f"  - intensity_ratio_by_distance.csv (I_fog/I_clean ratios)")
    if args.save_synthetic:
        print(f"  - synthetic_fog.mcap (~{len(synth_frames)} frames)")
        if args.keyframes and args.keyframes.exists():
            print(f"  - keyframe_metrics.csv (Chamfer/Hausdorff per landmark)")
            print(f"  - sanity_overlays/*.png ({len(keyframes)*2} overlay images)")
    print(f"{'='*70}\n")


if __name__ == '__main__':
    main()
