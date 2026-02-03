# LiDAR Fault Localization

Framework for **fault injection, evaluation, and visualization** of LiDAR degradation
(e.g. fog, rain) using KITTI sequences and KISS-ICP.

It automates:
- Fault injection into point clouds
- Odometry evaluation (KISS-ICP + EVO)
- Metric extraction (geometry, intensity, range)
- CSV + publication-ready plot generation

---

## Project Structure (simplified)

lidar-fault-localization/
├── data/ # KITTI data
├── external/ # KISS-ICP, EVO
├── results/ # CSVs and plots
├── src/
│ ├── lfi/ # Fault injection (fog, rain)
│ ├── lfa/ # Metric computation
│ └── lfl/ # Experiment runner + plotting
├── setup.sh
├── pyproject.toml
└── README.md


---

## Setup (recommended)

```bash
git clone <repo-url>
cd lidar-fault-localization

chmod +x setup.sh
./setup.sh

source venv/bin/activate
lfl_pipeline --help


---

## Running Experiments 

#CSV Output
python -m lfl.runner \
  --fault_model fog \
  --sequences 03 07 \
  --data_root data/kitti

#Publication-ready plots only (PDF, 600 DPI)
python -m lfl.runner \
  --fault_model fog \
  --sequences 03 07 \
  --generate_plots minimal \
  --plot_format pdf \
  --plot_dpi 600

#Custom fog visibility range
python -m lfl.runner \
  --fault_model fog \
  --sequence 07 \
  --fog_range 30 250 10

#Rain experiments
python -m lfl.runner \
  --fault_model rain \
  --sequences 03 07