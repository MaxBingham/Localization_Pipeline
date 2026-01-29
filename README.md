# Lidar-Fault-Localization

---

## Projektstruktur

```
lidar-fault-localization/
├── data/                 # Datensätze        
│   ├── kitti
│   │   ├── poses/
│   │   └── sequences/
│   └── lidaroc
│       ├── 5m/
│       │   ├── 2_cover/
│       │   ├── 4_mudDrop/
│       │   └── ...
│       │  
│       └── 10m/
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

1. Systemabhängigkeiten installieren
```
# Ubuntu/Debian
sudo apt update
sudo apt install python3-venv python3-pip python3-tk python3-dev build-essential cmake git

# CentOS/RHEL
sudo yum install python3 python3-pip python3-devel cmake git gcc gcc-c++

# Arch Linux
sudo pacman -S python python-pip python-tk cmake git base-devel
```

2. Repository clonen
```
git clone <repository-url>
cd lidar-fault-localization
```

3. Virtuelle Umgebung einrichten
```
python3 -m venv venv
source venv/bin/activate
```

4. Abhängigkeiten installieren
```
pip install -e .
```

5. KISS-ICP einrichten
```
# KISS-ICP wird automatisch mit lokalen Modifikationen für Fault-Injection eingerichtet
# Die modifizierte Version unterstützt Fog- und Rain-Fault-Modelle
```

6. Daten herunterladen
```
# KITTI Odometry Dataset von http://www.cvlibs.net/datasets/kitti/eval_odometry.php
# Entpacken nach data/kitti/
# Mindestens sequences/07/ und poses/ benötigt
```
```
# KITTI Odometry Dataset
# Download von http://www.cvlibs.net/datasets/kitti/eval_odometry.php
# Entpacken nach data/kitti/
```

---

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
# Plots für Point Cloud Metriken (Deletion/Backscattering vs Visibility)
# und Localization Metriken (APE/RPE vs Visibility) generieren
python -m lfl.plot_metrics

# Oder mit benutzerdefinierten Pfaden
python -m lfl.plot_metrics --results_dir results --output_dir results/plots
```

Die Plots werden als PNG-Dateien in `results/plots/` gespeichert.

### Batch-Experimente mit dem Runner

Für systematische Analysen verschiedener Fault-Parameter:

```bash
# Fog-Experimente mit verschiedenen Visibility-Werten
python -m lfl.runner --fault_model fog --sequence 07 --data_root data/kitti

# Rain-Experimente mit verschiedenen Rain-Rates
python -m lfl.runner --fault_model rain --sequence 07 --data_root data/kitti
```

Der Runner führt automatisch alle Konfigurationen aus und loggt alle Metriken in die CSV-Dateien.

---

## Fehlerbehebung (Troubleshooting)

### Python-Version nicht gefunden
```bash
# Verfügbare Python-Versionen überprüfen
python3 --version
python3.10 --version
python3.11 --version

# Auf Ubuntu/Debian
sudo apt install python3.10 python3.10-venv

# Auf Fedora/RHEL
sudo dnf install python3.10
```

### Berechtigungsfehler bei System-Installation
```bash
# Setup ohne sudo ausführen (manuelle Installation der System-Pakete)
sudo apt install python3-venv python3-pip python3-dev cmake git ninja-build
./setup.sh
```

### KISS-ICP Build-Fehler
```bash
# CMake und Ninja manuell installieren
sudo apt install cmake ninja-build     # Ubuntu
sudo dnf install cmake ninja-build     # Fedora

# Oder neueste Version aus Source installieren
pip install --upgrade cmake ninja
```

### KISS-ICP C++ Abhängigkeiten fehlen
KISS-ICP benötigt zusätzliche C++ Bibliotheken:
```bash
# Ubuntu/Debian
sudo apt install libeigen3-dev libtbb-dev

# Fedora
sudo dnf install eigen3-devel tbb-devel

# Arch Linux
sudo pacman -S eigen tbb

# openSUSE
sudo zypper install libeigen3-devel tbb-devel

# Hinweis: Sophus wird normalerweise automatisch heruntergeladen und kompiliert
# Nach Installation: KISS-ICP neu installieren
cd external/kiss-icp
pip install -e python
```

### KISS-ICP Build schlägt weiterhin fehl
Wenn die Installation weiterhin fehlschlägt:
```bash
# Build-Verzeichnis leeren und neu versuchen
cd external/kiss-icp
rm -rf build/
pip install -e python --no-build-isolation

# Oder: Systemweite Installation anstatt editable
pip install kiss-icp

# Build-Logs prüfen
cd external/kiss-icp
python -m pip install -e python -v 2>&1 | tee build.log
```

### Virtuelle Umgebung nicht aktiviert
```bash
# Nach Setup immer aktivieren
source venv/bin/activate

# Überprüfen
which python  # Sollte venv/bin/python zeigen
```

### Fehler beim Daten-Import
- Stelle sicher, dass KITTI-Daten korrekt heruntergeladen und entpackt wurden
- Pfad-Struktur: `data/kitti/sequences/07/`, `data/kitti/poses/07.txt`
- Überprüfe Dateiberechtigungen: `chmod -R 755 data/kitti/`

### Allgemeine Probleme
```bash
# Virtuelle Umgebung reaktivieren
source venv/bin/activate

# Abhängigkeiten neu installieren
pip install -e . --force-reinstall
pip install -e . --force-reinstall
```
