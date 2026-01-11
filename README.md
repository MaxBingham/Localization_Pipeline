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
├── requirements.txt
```

---

## Kurzanleitung

1. Python einrichten
```
sudo apt update
sudo apt install python3-venv python3-pip python3-tk
```

2. Repository clonen
```
git clone
```

3. Virtuelle Umgebung einrichten
```
cd lidar-fault-localization:
python3 -m venv venv
source venv/bin/activate
```

4. KISS-ICP instanz in external klonen:
```
cd external
git clone git@gitlab.lrz.de:David.B/kiss-icp.git
```

5. KISS-ICP einrichten:
```
cd kiss-icp
make editable
```
