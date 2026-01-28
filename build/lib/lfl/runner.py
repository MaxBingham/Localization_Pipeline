###Automated Runner for LFL Models###

import os
import subprocess
import argparse
from pathlib import Path
from tqdm import tqdm
import sys
from lfl.fault_stats_logger import FaultStatsLogger
from lfi.apply_fault_model import get_fault_stats, reset_fault_stats, load_fault_stats

def run_lfl_model(
                sequence: str, 
                visualize: bool,
                fault_model: str, 
                visibility: float,
                rain_rate: float,
                pbar=None
                ):
    
    """ 
    Runs the LFL model with specified parameters and returns success status and message.
    """

    cmd = [
        "python", "-m", "lfl.cli",
        "--sequence", sequence,
        "--fault_model", fault_model,
        "--visibility", str(visibility),
        "--rain_rate", str(rain_rate)
    ]
    if visualize:
        cmd.append("--visualize")   

    try:
        # Reset stats before each run
        reset_fault_stats()
        
        # Show startup message
        if pbar:
            pbar.set_postfix_str(f"Initializing... vis={visibility}")
        
        # Run with real-time output (not captured)
        result = subprocess.run(cmd, timeout=600)

        if result.returncode != 0:
            return False, f"FAILED - vis={visibility}", None
        else:
            # Load stats from file written by subprocess
            stats = load_fault_stats()
            return True, f"✓ vis={visibility}", stats
            
    except subprocess.TimeoutExpired:
        return False, f"TIMEOUT - vis={visibility} (exceeded 10 min)", None
    except Exception as e:
        return False, f"ERROR - vis={visibility}: {str(e)[:100]}", None
    
    

def main(): 
    parser = argparse.ArgumentParser(description="Automated Runner for LFL Models")
    parser.add_argument("--fault_model", required=True, choices=["fog", "rain"], help="Fault model to run (fog or rain)")
    parser.add_argument("--sequence", default="07", help="KITTI sequence to process (default: 07)")
    parser.add_argument("--sequences", nargs="+", default=None, help="List of sequences to run (overrides --sequence if provided)")
    parser.add_argument("--visualize", action="store_true", help="Enable visualization")
    
    args = parser.parse_args()
    
    fault_model = args.fault_model
    sequences = args.sequences if args.sequences else [args.sequence]
    visualize = args.visualize
    
    # Initialize stats logger
    logger = FaultStatsLogger("results")
    
    # Print startup info
    print(f"\n{'='*120}")
    print(f"  LIDAR FAULT LOCALIZATION RUNNER")
    print(f"  Fault Model: {fault_model.upper()}")
    print(f"  Sequences: {', '.join(sequences)}")
    print(f"  Stats will be saved to: {logger.get_stats_file()}")
    print(f"{'='*120}\n")
    
    # Calculate total configs for overall progress
    if fault_model == "fog":
        configs_per_seq = len(list(range(30, 251, 100)))
    elif fault_model == "rain":
        configs_per_seq = len(list(range(10, 101, 10)))
    else:
        configs_per_seq = 0
    
    total_configs = len(sequences) * configs_per_seq
    
    # Overall progress bar
    overall_pbar = tqdm(total=total_configs, desc="Overall Progress", position=0, leave=True, ncols=120, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]')
    
    # Statistics tracking
    stats = {"success": 0, "failed": 0, "errors": []}
    
    # Main sequence loop
    for seq_idx, sequence in enumerate(sequences, 1):
        print(f"\n{'='*120}")
        print(f"{'='*120}")
        print(f"  SEQUENCE {sequence}  ({seq_idx}/{len(sequences)})")
        print(f"{'='*120}")
        print(f"{'='*120}\n")
        
        if fault_model == "fog":
            visibility_levels = list(range(10, 251, 50))
            seq_pbar = tqdm(visibility_levels, desc=f"Seq {sequence} FOG Configs", position=1, leave=False, ncols=120, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{postfix}]')
            
            for idx, visibility in enumerate(seq_pbar, 1):
                print(f"  → Running FOG config {idx}/{len(visibility_levels)}: visibility={visibility}")
                success, msg, run_stats = run_lfl_model(sequence, visualize, fault_model, visibility, 0.0, seq_pbar)
                
                if success:
                    print(f"    ✓ COMPLETED: {msg}")
                    # Log stats to CSV
                    if run_stats:
                        logger.log_stats(
                            sequence=sequence,
                            fault_model=fault_model,
                            visibility=visibility,
                            rain_rate=0,
                            stats=run_stats
                        )
                    stats["success"] += 1
                else:
                    print(f"    ✗ FAILED: {msg}")
                    stats["failed"] += 1
                    stats["errors"].append(f"Seq {sequence} vis={visibility}: {msg}")
                
                seq_pbar.update(1)
                overall_pbar.update(1)
            seq_pbar.close()
                
        elif fault_model == "rain":
            rain_rates = list(range(10, 101, 10))
            seq_pbar = tqdm(rain_rates, desc=f"Seq {sequence} RAIN Configs", position=1, leave=False, ncols=120, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{postfix}]')
            
            for idx, rain_rate in enumerate(seq_pbar, 1):
                print(f"  → Running RAIN config {idx}/{len(rain_rates)}: rain_rate={rain_rate}")
                success, msg, run_stats = run_lfl_model(sequence, visualize, fault_model, 0.0, rain_rate, seq_pbar)
                
                if success:
                    print(f"    ✓ COMPLETED: {msg}")
                    # Log stats to CSV
                    if run_stats:
                        logger.log_stats(
                            sequence=sequence,
                            fault_model=fault_model,
                            visibility=0,
                            rain_rate=rain_rate,
                            stats=run_stats
                        )
                    stats["success"] += 1
                else:
                    print(f"    ✗ FAILED: {msg}")
                    stats["failed"] += 1
                    stats["errors"].append(f"Seq {sequence} rain={rain_rate}: {msg}")
                
                seq_pbar.update(1)
                overall_pbar.update(1)
            seq_pbar.close()
        else: 
            print("Please select a valid fault model: 'fog' or 'rain'.")
    
    overall_pbar.close()
    
    # Print summary
    print(f"\n{'='*120}")
    print(f"{'='*120}")
    print(f"  SUMMARY")
    print(f"{'='*120}")
    print(f"  Total Configs: {total_configs}")
    print(f"  ✓ Successful: {stats['success']}")
    print(f"  ✗ Failed: {stats['failed']}")
    
    if stats["errors"]:
        print(f"\n  Failed Configs:")
        for error in stats["errors"]:
            print(f"    • {error}")
    
    print(f"{'='*120}")
    print(f"{'='*120}\n")

if __name__ == "__main__":
    main()


