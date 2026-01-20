import numpy as np
import random
from pathlib import Path
from itertools import product
import matplotlib.pyplot as plt

from lfa.load_data import get_dir, get_bin_files, get_subdirectories, load_point_cloud
from lfa.metrics.distribution_histograms import compute_distribution_histograms
from lfa.metrics.hausdorff_distance import compare_point_clouds_hausdorff
from lfa.metrics.visualize import visualize_lidar_point_clouds



def compare_pointclouds(ref_folder: Path, oc_gt_folder: Path, args):
    """
    Compares point clouds from reference and occluded ground truth folders.
    
    :param ref_folder: Path to the reference point clouds
    :type ref_folder: Path
    :param oc_gt_folder: Path to the occluded ground truth point clouds
    :type oc_gt_folder: Path
    :param fault_model: Fault model to apply to the reference point clouds
    :type fault_model: str
    """

    # Holt sich alle Unterordner (Messungen) in den zu vergleichenden Ordnern
    ref_measurements = get_subdirectories(ref_folder)
    oc_gt_measurements = get_subdirectories(oc_gt_folder)

    # Sammelt alle Histogramme und Metriken
    all_histograms = []
    all_hausdorff_metrics = []
    bins = None
    labels = None

    num_iterations = 0

    # Vergleicht alle Messungen (Alle möglichen Kombinationen der einzelnen Messungen) paarweise
    for ref_measurement, oc_gt_measurement in product(ref_measurements, oc_gt_measurements):

        # Holt sich alle .bin Dateien in den Messungsordnern und bestimmt den Datensatz mit der geringeren Anzahl
        ref_bins = get_bin_files(ref_measurement)
        oc_gt_bins = get_bin_files(oc_gt_measurement)

        min_len = min(len(ref_bins), len(oc_gt_bins))

        # Vergleicht die Punktwolken paarweise
        for i in range(min_len):

            # Lädt die Punktwolken
            ref_data_file = ref_bins[i]
            oc_gt_data_file = oc_gt_bins[i]

            ref_data = load_point_cloud(str(ref_data_file))
            oc_gt_data = load_point_cloud(str(oc_gt_data_file))
            oc_model_data = load_point_cloud(str(ref_data_file), args.fault_model)

            data_list = {"Referenz": ref_data, "Occlusion - Ground Truth": oc_gt_data, "Occlusion - Model": oc_model_data}

            # Preprocessing
            for key, data in data_list.items():
                mask = (data[:, 2] >= -0.5) & (data[:, 0] <= 36.5)
                data_list[key] = data[mask]

            # Punkteverteilung auswerten und Histogramme sammeln
            bins, labels, histograms = compute_distribution_histograms(data_list, bin_width=1.0)
            all_histograms.append(histograms)
            
            # # Hausdorff Distance berechnen und sammeln
            # hausdorff_metrics = compare_point_clouds_hausdorff(data_list)
            # all_hausdorff_metrics.append(hausdorff_metrics)

            num_iterations += 1

    # Mittelt alle distribution histograms und plottet das Ergebnis
    if all_histograms and bins is not None and labels is not None:
        # Konvertiert Liste von Listen zu Array für einfachere Verarbeitung
        # Form: (num_iterations, num_labels, num_bins)
        all_histograms_array = np.array(all_histograms)
        
        # Mittelt über alle Iterationen
        averaged_histograms = np.mean(all_histograms_array, axis=0)
        
        # Plot
        plt.figure(figsize=(10, 6))
        bin_centers = 0.5 * (bins[:-1] + bins[1:])
        for hist, label in zip(averaged_histograms, labels):
            plt.plot(bin_centers, hist, marker='o', label=label)

        plt.xlabel("Entfernung der Punkte in m", fontsize=12)
        plt.ylabel("Anzahl der Punkte (Normiert auf saubere Referenz) in Prozent", fontsize=12)
        plt.title(f"Punktverteilung der LiDAR-Punktwolken (Mittel über {num_iterations} Frames) \n\n"
                  f"Sequenz: {args.sequence}, Verschmutzung: {args.oc_type}, Verschmutzungsgrad: {args.oc_level}, Fehlermodell: {args.fault_model}", 
                  fontsize=14)
        plt.grid(True)
        plt.legend(loc='upper right')
        plt.tight_layout()
        plt.ylim(bottom=0)
        plt.show()
    
    # # Mittelt alle Hausdorff Metriken
    # if all_hausdorff_metrics:
    #     # Konvertiert Liste von Dicts zu einem gemittelten Dict
    #     all_keys = all_hausdorff_metrics[0].keys()
    #     averaged_hausdorff = {}
        
    #     for key in all_keys:
    #         values = [metrics[key] for metrics in all_hausdorff_metrics]
    #         averaged_hausdorff[key] = {
    #             'mean': np.mean(values),
    #             'std': np.std(values),
    #             'min': np.min(values),
    #             'max': np.max(values)
    #         }
        
    #     # Ausgabe der Hausdorff Distance Metriken
    #     print("\n" + "="*60)
    #     print("Modified Hausdorff Distance Metriken")
    #     print("="*60)
    #     for comparison, stats in averaged_hausdorff.items():
    #         print(f"\n{comparison}:")
    #         print(f"  Mittelwert: {stats['mean']:.4f} m")
    #         print(f"  Std Abw.:   {stats['std']:.4f} m")
    #         print(f"  Min:        {stats['min']:.4f} m")
    #         print(f"  Max:        {stats['max']:.4f} m")
    #     print("="*60)






def run_lfa(args):

    ref_dir = get_dir(args.sequence, "cover")
    oc_gt_dir = get_dir(args.sequence, args.oc_type, args.oc_level)

    # ref_dir = "data/lidaroc/20m/10_test/1_low"
    # oc_gt_dir = "data/lidaroc/20m/10_test/1_low"

    # compare_pointclouds(ref_folder=Path(ref_dir), oc_gt_folder=Path(oc_gt_dir), args=args)

    if args.visualize:
        visualize_lidar_point_clouds(ref_folder=Path(ref_dir), oc_gt_folder=Path(oc_gt_dir), args=args)

    




 

