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

Das Script richtet automatisch die virtuelle Umgebung ein, installiert Abhängigkeiten und klont KISS-ICP.

### Manuelle Einrichtung

1. Python einrichten
```
sudo apt update
sudo apt install python3-venv python3-pip python3-tk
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

5. Daten herunterladen
```
# KITTI Odometry Dataset
# Download von http://www.cvlibs.net/datasets/kitti/eval_odometry.php
# Entpacken nach data/kitti/
```

---

## Kurzanleitung

1. lfl_pipeline command Übersicht
```
lfl_pipeline --help
```

2. Beispielaufruf
```
# Run KISS-ICP mit KITTI-Sequenz 03

lfl_pipeline --sequence 03     

# Run KISS-ICP mit KITTI-Sequenz 03 und dem dummy-Fehlermodell dirt
# Visualisiert Ergebnisse

lfl_pipeline --sequence 03 --visualize --fault_model dirt      
```

3. lfa command Übersicht
```
lfa --help
```

4. Beispielaufruf
```
# Analyse mit LIDAROC Sequen 20m, starker Verschmutzung, Fehlermodell dirt
# Metrik: Modified Hausdorff Distance

lfa --sequence 20m --oc_type mudDrop --oc_level high --fault_model dirt --metric hausdorff
   
```
