# fault_stats_logger.py
import csv
from pathlib import Path
from datetime import datetime

class FaultStatsLogger:
    """Append-only CSV logger for fault injection stats."""

    def __init__(self, results_dir: str = "results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
        self.file = self.results_dir / "fault_injection_stats.csv"

        self.fields = [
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

        if not self.file.exists():
            with open(self.file, "w", newline="") as f:
                csv.DictWriter(f, fieldnames=self.fields).writeheader()

    def log_stats(
        self,
        sequence: str,
        fault_model: str,
        visibility: float,
        rain_rate: float,
        stats: dict,
    ):
        """Write one stats row; percentages are derived for convenience."""
        total_points = max(stats.get("total_points", 0), 1)  # avoid div/0

        row = {
            "timestamp": datetime.now().isoformat(),
            "sequence": sequence,
            "fault_model": fault_model,
            "visibility": visibility if visibility else 0,
            "rain_rate": rain_rate if rain_rate else 0,
            "total_frames": stats.get("total_frames", 0),
            "total_points": stats.get("total_points", 0),
            "deleted_points": stats.get("total_deleted", 0),
            "deleted_percent": f"{100 * stats.get('total_deleted', 0) / total_points:.2f}",
            "backscattered_points": stats.get("total_backscattered", 0),
            "backscattered_percent": f"{100 * stats.get('total_backscattered', 0) / total_points:.2f}",
            "modified_points": stats.get("total_modified", 0),
            "modified_percent": f"{100 * stats.get('total_modified', 0) / total_points:.2f}",
        }

        with open(self.file, "a", newline="") as f:
            csv.DictWriter(f, fieldnames=self.fields).writerow(row)

    def get_stats_file(self) -> Path:
        return self.file
