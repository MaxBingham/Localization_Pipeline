# Lidar-Fault-Localization

---

## Projektstruktur

```
lidar-fault-localization/
├── data/                 # Datensätze        
│   ├── kitti
│   │   ├── poses/
│   │   └── sequences/
│   └── TO BE ADDED
│       ├── Fog   
│       │  
│       └── Rain
│
├── external
│   ├── evo             # Evo
│   └── kiss-icp        # Geklontes KISS-ICP Repository
│
├── results             # Ergebnisse von KISS-ICP und EVO
│
├── src
│   ├── lfa            # Implementierung von Analyse und Vergleich der Punktwolken
│   │   └── metrics/   # Implementierungen der Analyse-Metriken 
│   │   
│   ├── lfi                 # Funktion zur Fehler-Injektion
│   │   └── fault_models/   # Implementierungen der Fehlermodelle
│   │   
│   └── lfl                 # Automatiserung von KISS-ICP und EVO
│
├── venv
├── .gitignore
├── pyproject.toml          # Einstiegspunkt der lfa und lfi Automatisierungen
├── README.md
└── requirements.txt
```

---

## Einrichtung

### Automatische Einrichtung (empfohlen)

1. Repository clonen
```
git clone <repository-url>
cd lidar-fault-localization
```

2. Setup-Script ausführen
```
chmod +x setup.sh
./setup.sh
```

Das Script führt automatisch durch:
- Systemabhängigkeiten für verschiedene Linux-Distributionen installieren (Ubuntu, Fedora, RHEL, Arch, openSUSE)
- Python 3.10+ automatisch finden und verwenden
- Virtuelle Umgebung erstellen
- Alle Python-Abhängigkeiten installieren
- KISS-ICP klonen und modifizieren
- Installation validieren

**Unterstützte Distributionen:**
- Ubuntu/Debian (apt)
- Fedora (dnf)
- RHEL/CentOS (yum)
- Arch Linux (pacman)
- openSUSE (zypper)

3. Installation testen (optional aber empfohlen)
```bash
# Virtuelle Umgebung aktivieren
source venv/bin/activate

# Test-Kommando ausführen
lfl_pipeline --help
```

## Metriken und Visualisierung

Das System generiert automatisch zwei CSV-Dateien für detaillierte Metrik-Analysen:

### Point Cloud Metriken (`results/point_cloud_metrics.csv`)
- `total_frames`: Anzahl der verarbeiteten Frames
- `total_points`: Gesamtanzahl der Punkte
- `deleted_points`: Anzahl gelöschter Punkte durch Fault-Modelle
- `deleted_percent`: Prozentsatz gelöschter Punkte
- `backscattered_points`: Anzahl backscattered Punkte
- `backscattered_percent`: Prozentsatz backscattered Punkte
- `modified_points`: Gesamtanzahl modifizierter Punkte

### Localization Metriken (`results/localization_metrics.csv`)
- `ape_rmse`, `ape_mean`, `ape_median`, `ape_std`: Absolute Pose Error Metriken
- `rpe_rmse`, `rpe_mean`, `rpe_median`, `rpe_std`: Relative Pose Error Metriken

### Automatische Plots generieren

Nach dem Ausführen von Experimenten können Plots generiert werden:

```bash
# Alle Plots generieren (distance-based, visibility-based, localization, EVO trajectories)
python -m lfl.plot_metrics --run_name <run_name> --evo_plots
```

Die Plots werden als PNG-Dateien in `results/plots/<run_name>/` gespeichert.

### Batch-Experimente mit dem Runner

Für systematische Analysen verschiedener Fault-Parameter:

```bash
# Fog-Experimente mit verschiedenen Visibility-Werten (default: distance metric)
python -m lfl.runner --fault_model fog --sequence 07 --data_root data/kitti

# Fog-Experimente mit Chamfer-Distanz-Metrik
python -m lfl.runner --fault_model fog --sequence 07 --fog_metric chamfer --data_root data/kitti

# Rain-Experimente mit verschiedenen Rain-Rates
python -m lfl.runner --fault_model rain --sequence 07 --data_root data/kitti
```

Der Runner führt automatisch alle Konfigurationen aus und loggt alle Metriken in die CSV-Dateien.

#### Verfügbare Parameter

- `--fault_model {fog, rain}`: Fault-Modell (erforderlich)
- `--sequence`: KITTI Sequenz (z.B. 07)
- `--fog_range START END STEP`: Visibility-Bereich für Fog-Experimente (Ganzzahlen)
- `--rain_range START END STEP`: Rain-Rate-Bereich für Rain-Experimente (Ganzzahlen)
- `--fog_metric {distance, chamfer}`: Fog-Parametrisierung (default: `distance`)
  - `distance`: Optimiert für Distanz-Metrik (Standard)
  - `chamfer`: Optimiert für Chamfer-Distanz-Metrik
- `--data_root`: Pfad zum KITTI Datensatz (default: `data/kitti`)

---

