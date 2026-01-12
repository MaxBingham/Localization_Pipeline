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
│
├── external
│   ├── evo             # Evo
│   └── kiss-icp        # Geklontes KISS-ICP Repository
│
├── results             # Ergebnisse von KISS-ICP und EVO
│
├── src
│   ├── lfi    
│   │   └── fault_models/   # Implementierungen der Fehlermodelle
│   │   
│   └── lfl                 # Automatiserung von KISS-ICP und EVO
│
├── venv
├── .gitignore
├── pyproject.toml          # Einstiegspunkt lfl-Pipeline
├── README.md
└── requirements.txt
```

---

## Einrichtung

1. Python einrichten
```
sudo apt update
sudo apt install python3-venv python3-pip python3-tk
```

2. Repository clonen
```
git clone git@gitlab.lrz.de:David.B/lidar-fault-localization.git
```

3. Virtuelle Umgebung einrichten
```
cd lidar-fault-localization
python3 -m venv venv
source venv/bin/activate
```

4. KISS-ICP Instanz in external/ clonen
```
cd external
git clone git@gitlab.lrz.de:David.B/kiss-icp.git
```

5. KISS-ICP einrichten
```
cd kiss-icp
make editable
```

6. Benötigte libraries installieren
```
cd ../../
pip install requirements.txt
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
