###Automated Runner for LFL Models###

import os
import subprocess
import argparse  # Added for command-line args
from pathlib import Path

def run_lfl_model(
                sequence: str, 
                visualize: bool,  # Fixed type
                fault_model: str, 
                visibility: float,  # Fixed typo
                rain_rate: float
                ) -> Path:
    
    """ 
    Runs the LFL model with specified parameters and returns the path to the results directory.
    """

    cmd = [
        "python", "-m", "src.lfl.cli",
        "--sequence", sequence,
        "--fault_model", fault_model,
        "--visibility", str(visibility),  # Fixed
        "--rain_rate", str(rain_rate)
    ]
    if visualize:
        cmd.append("--visualize")   

    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Error in config visibility={visibility}: {result.stderr}")
    else:
        print(f"Completed visibility={visibility}")
    

def main(): 
    parser = argparse.ArgumentParser(description="Automated Runner for LFL Models")
    parser.add_argument("--fault_model", required=True, choices=["fog", "rain"], help="Fault model to run (fog or rain)")
    parser.add_argument("--sequence", default="07", help="KITTI sequence to process (default: 07)")  # Keep for backward compatibility
    parser.add_argument("--sequences", nargs="+", default=None, help="List of sequences to run (overrides --sequence if provided)")
    parser.add_argument("--visualize", action="store_true", help="Enable visualization")
    
    args = parser.parse_args()
    
    fault_model = args.fault_model
    sequences = args.sequences if args.sequences else [args.sequence]
    visualize = args.visualize
    
    for sequence in sequences:
        print(f"Running for sequence {sequence}")
        if fault_model == "fog":
            for visibility in range(10, 251, 50):  # Fixed typo
                run_lfl_model(sequence, visualize, fault_model, visibility, 0.0)
        elif fault_model == "rain":
            for rain_rate in range(10, 101, 10):
                run_lfl_model(sequence, visualize, fault_model, 0.0, rain_rate)
        else: 
            print("Please select a valid fault model: 'fog' or 'rain'.")

if __name__ == "__main__":
    main()


