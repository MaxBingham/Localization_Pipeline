# fault_stats_logger.py
import csv
from pathlib import Path
from datetime import datetime
import json
import subprocess
import numpy as np

class FaultStatsLogger:
    """Logger for fault injection stats organized per-sequence with separate CSVs."""

    def __init__(self, run_dir: str = "results/run_default"):
        """
        Initialize logger with run-specific directory structure.
        
        Args:
            run_dir: Base run directory (e.g., "results/run_fog_vis50-250_20260203_183045")
                    Will create seq_XX subdirectories within this
        """
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self._seq_dirs = {}  # Cache of sequence directories

        self.pc_fields = [
            "timestamp",
            "fault_model",
            "visibility",
            "rain_rate",
            "total_frames",
            "total_points",
            "deleted_points",
            "deleted_percent",
            "backscattered_points",
            "backscattered_percent",
            "modified_points",
            "modified_percent",
            "intensity_atten_mean",
            "intensity_atten_median",
            "intensity_atten_std",
        ]

        # Localization metrics CSV
        self.loc_fields = [
            "timestamp",
            "fault_model",
            "visibility",
            "rain_rate",
            "ape_rmse",
            "ape_mean",
            "ape_median",
            "ape_std",
            "rpe_rmse",
            "rpe_mean",
            "rpe_median",
            "rpe_std",
        ]
        
        # Distance-binned metrics CSV
        self.dist_fields = [
            "timestamp",
            "fault_model",
            "visibility",
            "rain_rate",
            "distance_min",
            "distance_max",
            "distance_center",
            "total_points",
            "modified_points",
            "modified_percent",
            "deleted_points",
            "deleted_percent",
            "backscattered_points",
            "backscattered_percent",
        ]

    def _ensure_sequence_dir(self, sequence: str) -> Path:
        """Ensure sequence directory exists and cache it."""
        if sequence not in self._seq_dirs:
            seq_dir = self.run_dir / f"seq_{sequence}"
            seq_dir.mkdir(parents=True, exist_ok=True)
            self._seq_dirs[sequence] = seq_dir
        return self._seq_dirs[sequence]

    def _get_csv_files(self, sequence: str) -> tuple:
        """Get CSV file paths for a sequence."""
        seq_dir = self._ensure_sequence_dir(sequence)
        pc_file = seq_dir / "point_cloud_metrics.csv"
        loc_file = seq_dir / "localization_metrics.csv"
        dist_file = seq_dir / "distance_metrics.csv"
        
        # Initialize CSVs if they don't exist
        if not pc_file.exists():
            with open(pc_file, "w", newline="") as f:
                csv.DictWriter(f, fieldnames=self.pc_fields).writeheader()
        
        if not loc_file.exists():
            with open(loc_file, "w", newline="") as f:
                csv.DictWriter(f, fieldnames=self.loc_fields).writeheader()
        
        if not dist_file.exists():
            with open(dist_file, "w", newline="") as f:
                csv.DictWriter(f, fieldnames=self.dist_fields).writeheader()
        
        return pc_file, loc_file, dist_file

    def _get_base_row(self, fault_model: str, visibility: float, rain_rate: float) -> dict:
        """Get common fields for both CSV types (removed sequence field)."""
        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "fault_model": fault_model,
            "visibility": visibility or 0,
            "rain_rate": rain_rate or 0,
        }

    def log_point_cloud_stats(
        self,
        sequence: str,
        fault_model: str,
        visibility: float,
        rain_rate: float,
        stats: dict,
    ):
        """Write point cloud stats row to sequence-specific CSV."""
        pc_file, _, _ = self._get_csv_files(sequence)
        total_points = max(stats.get("total_points", 0), 1)  # avoid div/0

        row = self._get_base_row(fault_model, visibility, rain_rate)
        row.update({
            "total_frames": stats.get("total_frames", 0),
            "total_points": stats.get("total_points", 0),
            "deleted_points": stats.get("total_deleted", 0),
            "deleted_percent": f"{100 * stats.get('total_deleted', 0) / total_points:.2f}",
            "backscattered_points": stats.get("total_backscattered", 0),
            "backscattered_percent": f"{100 * stats.get('total_backscattered', 0) / total_points:.2f}",
            "modified_points": stats.get("total_modified", 0),
            "modified_percent": f"{100 * stats.get('total_modified', 0) / total_points:.2f}",
            "intensity_atten_mean": f"{stats.get('intensity_atten_mean', 0.0):.4f}",
            "intensity_atten_median": f"{stats.get('intensity_atten_median', 0.0):.4f}",
            "intensity_atten_std": f"{stats.get('intensity_atten_std', 0.0):.4f}",
        })

        with open(pc_file, "a", newline="") as f:
            csv.DictWriter(f, fieldnames=self.pc_fields).writerow(row)

    def log_localization_stats(
        self,
        sequence: str,
        fault_model: str,
        visibility: float,
        rain_rate: float,
        evo_metrics: dict,
    ):
        """Log localization metrics from EVO results to sequence-specific CSV."""
        _, loc_file, _ = self._get_csv_files(sequence)
        try:
            ape_stats = evo_metrics.get("ape", {})
            rpe_stats = evo_metrics.get("rpe", {})

            row = self._get_base_row(fault_model, visibility, rain_rate)
            row.update({
                "ape_rmse": ape_stats.get("rmse", 0),
                "ape_mean": ape_stats.get("mean", 0),
                "ape_median": ape_stats.get("median", 0),
                "ape_std": ape_stats.get("std", 0),
                "rpe_rmse": rpe_stats.get("rmse", 0),
                "rpe_mean": rpe_stats.get("mean", 0),
                "rpe_median": rpe_stats.get("median", 0),
                "rpe_std": rpe_stats.get("std", 0),
            })

            with open(loc_file, "a", newline="") as f:
                csv.DictWriter(f, fieldnames=self.loc_fields).writerow(row)

        except Exception as e:
            print(f"Warning: Could not log localization metrics for seq {sequence}: {e}")
    
    def log_distance_stats(
        self,
        sequence: str,
        fault_model: str,
        visibility: float,
        rain_rate: float,
        distance_stats: list,
    ):
        """Log distance-binned statistics to sequence-specific CSV.
        
        Args:
            distance_stats: List of dicts with keys: distance_min, distance_max, distance_center,
                           total, modified, deleted, backscattered, *_percent
        """
        if not distance_stats:
            return
        
        _, _, dist_file = self._get_csv_files(sequence)
        base_row = self._get_base_row(fault_model, visibility, rain_rate)
        
        for stat in distance_stats:
            row = base_row.copy()
            row.update({
                "distance_min": stat["distance_min"],
                "distance_max": stat["distance_max"],
                "distance_center": stat["distance_center"],
                "total_points": stat["total"],
                "modified_points": stat["modified"],
                "modified_percent": f"{stat['modified_percent']:.2f}",
                "deleted_points": stat["deleted"],
                "deleted_percent": f"{stat['deleted_percent']:.2f}",
                "backscattered_points": stat["backscattered"],
                "backscattered_percent": f"{stat['backscattered_percent']:.2f}",
            })
            
            with open(dist_file, "a", newline="") as f:
                csv.DictWriter(f, fieldnames=self.dist_fields).writerow(row)

    def get_point_cloud_file(self, sequence: str) -> Path:
        """Get point cloud metrics CSV path for a sequence."""
        pc_file, _, _ = self._get_csv_files(sequence)
        return pc_file

    def get_localization_file(self, sequence: str) -> Path:
        """Get localization metrics CSV path for a sequence."""
        _, loc_file, _ = self._get_csv_files(sequence)
        return loc_file
    
    def get_distance_file(self, sequence: str) -> Path:
        """Get distance metrics CSV path for a sequence."""
        _, _, dist_file = self._get_csv_files(sequence)
        return dist_file
    
    def get_sequence_dir(self, sequence: str) -> Path:
        """Get the directory for a specific sequence."""
        return self._ensure_sequence_dir(sequence)
    
    def get_run_dir(self) -> Path:
        """Get the root run directory."""
        return self.run_dir
