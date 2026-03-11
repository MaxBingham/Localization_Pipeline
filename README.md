# MCAP Fog Validation (`feature/mcap`)

This branch is used for **validation** of the synthetic fog model.
It compares the statistics of **real fog** recordings (MCAP) against
**synthetically generated fog** (applied to clean LiDAR data) to determine
how closely the simulation matches reality.

Metrics produced include extinction coefficients, survival/deletion curves,
intensity attenuation ratios, and geometric distances (Chamfer, Hausdorff).

---

## Repository Layout

```
MCAP/
├── matched1.yaml … matched5.yaml   # per-match keyframe definitions
├── keyframes.yaml                   # (optional) single-match shorthand
├── data/mcap/                       # place MCAP recordings here
├── src/
│   ├── lfa/mcap_validation/         # validation pipeline (loader, metrics, CLI)
│   ├── lfi/                         # fault injection (fog / rain models)
│   └── lfl/                         # experiment runner (KITTI pipeline, not used here)
├── kiss_icp_modifications/          # patched KISS-ICP (used by lfl, not by validation)
├── results/                         # generated output (git-ignored)
├── setup.sh                         # full environment bootstrap
├── pyproject.toml
└── requirements.txt
```

---

## Installation

```bash
git clone <repo-url>
cd MCAP
git checkout feature/mcap

# Option A — automated (installs system deps + venv + packages)
chmod +x setup.sh
./setup.sh
source venv/bin/activate

# Option B — manual
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

The MCAP-specific packages (`mcap`, `mcap-ros2-support`) are already listed in
`requirements.txt`.

---

## Data Preparation

Place (or symlink) your MCAP recordings into `data/mcap/`.
Each `matchedN.yaml` file already contains absolute paths to the clean and fog
recordings under its `paths:` section — update those paths to match your
machine.

---

## Usage

The pipeline is run **once per matched sequence**.
Five matched sequences are provided (`matched1.yaml` – `matched5.yaml`), each
covering a different driving scenario (Autobahn, Landstraße, Innerstädtisch,
etc.).

### Stage selection

Two independent analysis stages can be run individually or together:

| Flag | Stage | What it produces |
|---|---|---|
| `--distributional` | Stage 1 | Extinction coefficients, survival/deletion curves, intensity ratios |
| `--geometric` | Stage 2 | Per-keyframe Chamfer, Hausdorff, intensity metrics (requires `--keyframes`) |

If **neither** flag is given, **both** stages run (backward compatible).

### Distributional only (Stage 1)

```bash
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --distributional \
    --keyframes matched1.yaml \
    --visibility 100 \
    --output results/validation
```

### Geometric only (Stage 2)

```bash
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --geometric \
    --keyframes matched1.yaml \
    --visibility 100 \
    --output results/validation
```

### Both stages (default)

```bash
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched1.yaml \
    --visibility 100 \
    --output results/validation
```

### With plots

```bash
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched1.yaml \
    --visibility 100 \
    --generate-plots \
    --plot-format pdf --plot-dpi 600 \
    --output results/validation
```

### Trim long recordings

Some matches need temporal trimming (e.g. `matched2.yaml` encodes the offsets
in the filename). Use the trim flags:

```bash
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched2.yaml \
    --visibility 140 \
    --skip_seconds_clean 16.629 --max_frames_clean 338 \
    --skip_seconds_fog 8.818   --max_frames_fog 283 \
    --output results/validation
```

### Repeat for every match

```bash
# Match 1 — Autobahn
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched1.yaml --visibility 100 \
    --output results/validation

# Match 2 — Autobahnauffahrt
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched2.yaml --visibility 140 \
    --skip_seconds_clean 16.629 --max_frames_clean 338 \
    --skip_seconds_fog 8.818   --max_frames_fog 283 \
    --output results/validation

# Match 3 — Landstraße
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched3.yaml --visibility 100 \
    --output results/validation

# Match 4 — Innerstädtisch
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched4.yaml --visibility 100 \
    --output results/validation

# Match 5 — Garching Marktplatz
PYTHONPATH=src python -m lfa.mcap_validation.cli \
    --keyframes matched5.yaml --visibility 100 \
    --output results/validation
```

---

## CLI Reference

| Flag | Description |
|---|---|
| `--distributional` | Run Stage 1 only (distributional comparison) |
| `--geometric` | Run Stage 2 only (geometric comparison, requires `--keyframes`) |
| `--keyframes` | YAML with matched frame pairs / MCAP paths (recommended) |
| `--clean` / `--real_fog` | Explicit MCAP paths (override YAML `paths:`) |
| `--visibility` | Target fog visibility in metres (**required**) |
| `--save_synthetic` | Write the synthetic fog MCAP to disk |
| `--generate-plots` | Auto-generate plots after validation |
| `--plot-format` | `png` (default), `pdf`, or `svg` |
| `--plot-dpi` | Plot resolution (default `150`) |
| `--no-sanity-checks` | Skip BEV overlay image generation |
| `--topic` | LiDAR topic (default `/sensing/lidar/concatenated/pointcloud`) |
| `--voxel_size` | Voxel downsampling size in metres (default `0.2`) |
| `--skip_seconds_clean` | Skip first N seconds of the clean MCAP |
| `--skip_seconds_fog` | Skip first N seconds of the fog MCAP |
| `--max_frames_clean` | Max frames to load from clean MCAP |
| `--max_frames_fog` | Max frames to load from fog MCAP |
| `--sample_frames` | Overlay every N-th frame (default `10`, `0` = disable) |

If neither `--distributional` nor `--geometric` is given, both stages run.

---

## Output

Each run creates a timestamped subdirectory:

```
results/validation/match1_data_<timestamp>/
├── aggregate_metrics.csv           # extinction coeff, RMSE, correlation
├── range_binned_metrics.csv        # survival / deletion curves by distance
├── intensity_ratio_by_distance.csv # intensity attenuation ratios
├── keyframe_metrics_detailed.csv   # per-frame Chamfer / Hausdorff (Stage 2)
├── keyframe_metrics_summary.csv    # aggregated stats per sequence (Stage 2)
├── sanity_overlays/                # BEV overlay images (Stage 2)
└── plots/                          # generated plots (--generate-plots)
```

---

## Matched Sequence YAML Format

```yaml
paths:
  clean: /absolute/path/to/clean.mcap
  real_fog: /absolute/path/to/fog.mcap

keyframes:
  - clean_time: [<epoch_start>, <duration_seconds>]
    fog_time:   [<epoch_start>, <duration_seconds>]
    label: descriptive_name
```

Timestamps are absolute Unix epoch values. Duration defines the temporal window
to extract from each recording.

### Object-level ROI cropping

To compare a specific object (e.g. a street sign or guardrail) instead of the
full frame, add an `roi` block to a keyframe entry. The ROI defines a 3D
axis-aligned bounding box in the LiDAR sensor frame. Only points inside the
box are used for the geometric comparison.

```yaml
keyframes:
  # Full-frame comparison (no roi)
  - clean_idx: 50
    fog_idx: 42
    label: full_frame_landmark

  # Object-level comparison (cropped to street sign)
  - clean_idx: 120
    fog_idx: 102
    label: street_sign_A
    roi:
      x_min: 10.0
      x_max: 13.0
      y_min: -1.5
      y_max: 1.5
      z_min: 0.0
      z_max: 4.0
```

Any axis can be omitted to leave it unconstrained (e.g. omit `z_min`/`z_max`
to select a vertical column). The ROI works with both timestamp and index
modes and can be mixed freely — some keyframes full-frame, others cropped.
