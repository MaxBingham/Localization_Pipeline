"""
Logs fault injection statistics to CSV files.
"""

import csv
import os
from pathlib import Path
from datetime import datetime


class FaultStatsLogger:
    def __init__(self, results_dir: str = "results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
        self.stats_file = self.results_dir / "fault_injection_stats.csv"
        
        # Create CSV header if file doesn't exist
        if not self.stats_file.exists():
            self._write_header()
    
    def _write_header(self):
        """Write CSV header"""
        headers = [
            "timestamp",
            "sequence",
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
        ]
        with open(self.stats_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
    
    def log_stats(self, sequence: str, fault_model: str, visibility: float, 
                  rain_rate: float, stats: dict):
        """
        Log fault injection statistics to CSV
        
        Args:
            sequence: Sequence ID (e.g., "00")
            fault_model: Fault model name (e.g., "fog", "rain")
            visibility: Visibility parameter (for fog)
            rain_rate: Rain rate parameter (for rain)
            stats: Dictionary with keys: total_frames, total_points, total_deleted, 
                   total_backscattered, total_modified
        """
        total_points = stats.get("total_points", 1)  # Avoid division by zero
        
        row = {
            "timestamp": datetime.now().isoformat(),
            "sequence": sequence,
            "fault_model": fault_model,
            "visibility": visibility if visibility > 0 else "-",
            "rain_rate": rain_rate if rain_rate > 0 else "-",
            "total_frames": stats.get("total_frames", 0),
            "total_points": total_points,
            "deleted_points": stats.get("total_deleted", 0),
            "deleted_percent": f"{100 * stats.get('total_deleted', 0) / total_points:.2f}" if total_points > 0 else 0,
            "backscattered_points": stats.get("total_backscattered", 0),
            "backscattered_percent": f"{100 * stats.get('total_backscattered', 0) / total_points:.2f}" if total_points > 0 else 0,
            "modified_points": stats.get("total_modified", 0),
            "modified_percent": f"{100 * stats.get('total_modified', 0) / total_points:.2f}" if total_points > 0 else 0,
        }
        
        with open(self.stats_file, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=row.keys())
            writer.writerow(row)
        
        print(f"\n✓ Stats logged to {self.stats_file}")
    
    def get_stats_file(self):
        """Return path to stats CSV file"""
        return self.stats_file


if __name__ == "__main__":
    # Example usage
    logger = FaultStatsLogger()
    
    stats = {
        "total_frames": 100,
        "total_points": 450000,
        "total_deleted": 45000,
        "total_backscattered": 22500,
        "total_modified": 67500,
    }
    
    logger.log_stats(sequence="00", fault_model="fog", visibility=50, rain_rate=0, stats=stats)
    print(f"Stats saved to: {logger.get_stats_file()}")
