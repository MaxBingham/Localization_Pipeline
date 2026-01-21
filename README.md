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

7. Automatisierungen verfügbar machen
```
pip install e .

pip install e external/kiss-icp/python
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
