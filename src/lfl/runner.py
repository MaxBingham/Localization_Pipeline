###Automated Runner for LFL Models###

import os
import subprocess
import argparse
import json
from pathlib import Path
from tqdm import tqdm
import sys
from lfl.fault_stats_logger import FaultStatsLogger
from lfi.apply_fault_model import save_fault_stats, reset_fault_stats, load_fault_stats

def run_lfl_model(
    sequence: str,
    visualize: bool,
    fault_model: str,
    visibility: float | None,
    rain_rate: float | None,
    data_root: str,
    pbar=None,
):
    """Run one LFL experiment and return (ok, message, stats_dict)."""

    cmd = [
        "python",
        "-m",
        "lfl.cli",
        "--sequence",
        sequence,
        "--fault_model",
        fault_model,
        "--data_root",
        data_root,
    ]

    if visualize:
        cmd.append("--visualize")

    if fault_model == "fog" and visibility is not None:
        cmd += ["--visibility", str(visibility)]
    if fault_model == "rain" and rain_rate is not None:
        cmd += ["--rain_rate", str(rain_rate)]

    try:
        reset_fault_stats()

        if pbar:
            pbar.set_postfix_str(f"Running vis={visibility} rain={rain_rate}")

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)

        if result.returncode != 0:
            return False, result.stderr.strip() or "FAILED", None

        stats = json.loads(result.stderr)
        # Print the captured stdout to show progress and metrics
        print(result.stdout)
        return True, "ok", stats

    except subprocess.TimeoutExpired:
        return False, "TIMEOUT (600s)", None
    except Exception as e:
        return False, f"ERROR: {str(e)[:120]}", None
    
    

def main():
    parser = argparse.ArgumentParser(description="Automated Runner for LFL Models")
    parser.add_argument("--fault_model", required=True, choices=["fog", "rain"], help="Fault model to run")
    parser.add_argument("--sequence", default="07", help="Single KITTI sequence (default: 07)")
    parser.add_argument("--sequences", nargs="+", default=None, help="List of sequences (overrides --sequence)")
    parser.add_argument("--data_root", default="data/kitti", help="Root directory of KITTI data")
    parser.add_argument("--visualize", action="store_true", help="Enable visualization")

    args = parser.parse_args()

    fault_model = args.fault_model
    sequences = args.sequences if args.sequences else [args.sequence]
    visualize = args.visualize
    data_root = args.data_root

    logger = FaultStatsLogger("results")

    print(f"\n{'='*120}")
    print("  LIDAR FAULT LOCALIZATION RUNNER")
    print(f"  Fault Model: {fault_model.upper()}")
    print(f"  Sequences: {', '.join(sequences)}")
    print(f"  Stats will be saved to: {logger.get_stats_file()}")
    print(f"{'='*120}\n")

    if fault_model == "fog":
        configs = list(range(40, 251, 100))
    else:
        configs = list(range(10, 101, 10))

    total_configs = len(sequences) * len(configs)

    overall_pbar = tqdm(total=total_configs, desc="Overall Progress", position=0, leave=True, ncols=120, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]')

    stats = {"success": 0, "failed": 0, "errors": []}

    for seq_idx, sequence in enumerate(sequences, 1):
        print(f"\n{'='*120}")
        print(f"  SEQUENCE {sequence}  ({seq_idx}/{len(sequences)})")
        print(f"{'='*120}\n")

        seq_pbar = tqdm(configs, desc=f"Seq {sequence} {fault_model.upper()} Configs", position=1, leave=False, ncols=120, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{postfix}]')

        for idx, level in enumerate(seq_pbar, 1):
            if fault_model == "fog":
                visibility, rain_rate = level, None
                print(f"  → Running FOG config {idx}/{len(configs)}: visibility={visibility}")
            else:
                visibility, rain_rate = None, level
                print(f"  → Running RAIN config {idx}/{len(configs)}: rain_rate={rain_rate}")

            success, msg, run_stats = run_lfl_model(
                sequence=sequence,
                visualize=visualize,
                fault_model=fault_model,
                visibility=visibility,
                rain_rate=rain_rate,
                data_root=data_root,
                pbar=seq_pbar,
            )

            if success:
                print(f"    ✓ COMPLETED")
                if run_stats:
                    logger.log_stats(
                        sequence=sequence,
                        fault_model=fault_model,
                        visibility=visibility or 0,
                        rain_rate=rain_rate or 0,
                        stats=run_stats,
                    )
                stats["success"] += 1
            else:
                print(f"    ✗ FAILED: {msg}")
                stats["failed"] += 1
                label = f"vis={visibility}" if visibility is not None else f"rain={rain_rate}"
                stats["errors"].append(f"Seq {sequence} {label}: {msg}")

            seq_pbar.update(1)
            overall_pbar.update(1)

        seq_pbar.close()

    overall_pbar.close()

    print(f"\n{'='*120}")
    print("  SUMMARY")
    print(f"  Total Configs: {total_configs}")
    print(f"  ✓ Successful: {stats['success']}")
    print(f"  ✗ Failed: {stats['failed']}")

    if stats["errors"]:
        print(f"\n  Failed Configs:")
        for error in stats["errors"]:
            print(f"    • {error}")

    print(f"{'='*120}\n")

if __name__ == "__main__":
    main()

