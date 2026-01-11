import argparse
from lfl.lfl_pipeline import run_lfl

def main():
    parser = argparse.ArgumentParser("lfl_pipeline")

    parser.add_argument("--sequence", required=True)
    parser.add_argument("--visualize", action="store_true")
    parser.add_argument("--data_root", default="data/kitti")

    args = parser.parse_args()
    run_lfl(args)
