import argparse
from lfl.lfl_pipeline import run_lfl

class CustomHelpFormatter(argparse.HelpFormatter):
    def __init__(self, prog):
        # Breite der gesamten Help-Anzeige = 100, 
        # Einrückung der Beschreibung = 2, Einrückung der Argumente = 4
        super().__init__(prog, width=100, max_help_position=60)

def main():
    parser = argparse.ArgumentParser(
        prog="lfl_pipeline",
        description="Pipeline for Lidar Fault Localization",
        formatter_class=CustomHelpFormatter
    )

    parser.add_argument(
        "--sequence",
        required=True,
        help="KITTI sequence to process (e.g., 00, 01, ... 21)"
    )
    parser.add_argument(
        "--data_root",
        default="data/kitti",
        help="Root directory of KITTI data (Standard: data/kitti)"
    )
    parser.add_argument(
        "--visualize",
        action="store_true",
        help="[Optional] Whether to visualize the results"
    )
    parser.add_argument(
        "--fault_model",
        default="None",
        help="[Optional] Fault model to apply (e.g., dirt, fog, rain)"
    )
    parser.add_argument(
        "--visibility",
        type=float,
        default=0.1,
        help="[Optional] Visibility parameter for fog (default: 0.1)"
    )
    parser.add_argument(
        "--rain_rate",
        type=float,
        default=10.0,
        help="[Optional] Rain rate parameter for rain (default: 10.0)"
    )

    args = parser.parse_args()
    run_lfl(args)

if __name__ == "__main__":
    main()

