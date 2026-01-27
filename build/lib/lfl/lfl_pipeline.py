
import subprocess
import os
from pathlib import Path

def run_kiss_icp(sequence, data_root, visualize, fault_model, visibility, rain_rate):
    cmd = [
        "kiss_icp_pipeline",
        "--dataloader", "kitti",
        "--sequence", sequence,
    ]

    if visualize:
        cmd.append("--visualize")

    if fault_model.lower() != "none":
        cmd.append("--fault_model")
        cmd.append(fault_model.lower())
        cmd.append("--visibility")
        cmd.append(str(visibility))
        cmd.append("--rain_rate")
        cmd.append(str(rain_rate))

    cmd.append(f"../../../{data_root}")

    env = os.environ.copy()
    env['kiss_icp_out_dir'] = str(Path(__file__).parent.parent.parent / "results")

    subprocess.run(cmd, check=True, cwd=Path("external/kiss-icp/config"), env=env)

    # latest → echter Ordner
    results_root = Path(__file__).parent.parent.parent / "results"
    latest = results_root / "latest"
    return latest.resolve()



def run_evo(sequence, result_dir, visualize):
    gt = f"{sequence}_gt_kitti.txt"
    est = f"{sequence}_poses_kitti.txt"

    out_dir = result_dir / "evo"
    out_dir.mkdir(exist_ok=True)

    ape_cmd = [
        "evo_ape", "kitti",
        gt, est,
        "--save_results", str(out_dir / "ape.zip"),
    ]

    rpe_cmd = [
        "evo_rpe", "kitti",
        gt, est,
        "--save_results", str(out_dir / "rpe.zip"),
    ]

    if visualize:
        ape_cmd += [
            "--plot",
            "--plot_mode", "xz",
            "--save_plot", str(out_dir / "ape_xz.png"),
        ]
        rpe_cmd += [
            "--plot",
            "--plot_mode", "xz",
            "--save_plot", str(out_dir / "rpe_xz.png"),
        ]

    subprocess.run(ape_cmd, cwd=result_dir, check=True)
    subprocess.run(rpe_cmd, cwd=result_dir, check=True)




def run_lfl(args):
    result_dir = run_kiss_icp(
        sequence=args.sequence,
        data_root=args.data_root,
        visualize=args.visualize,
        fault_model=args.fault_model,        visibility=args.visibility,
        rain_rate=args.rain_rate,
    )

    run_evo(
        sequence=args.sequence,
        result_dir=result_dir,
        visualize=args.visualize,
    )

