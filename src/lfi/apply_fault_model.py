from pathlib import Path
import numpy as np
from lfi.fault_models.dirt import apply_dirt


def apply_fault_model(points: np.ndarray, faultmodel: str) -> np.ndarray:
    """
    Applies a fault model to the point cloud by randomly removing points. Chooses python files based in lfi/fault_models/
    Args:
        points (np.ndarray): Input point cloud of shape (N, 3).
        faultmodel (str): The fault model to apply. 
    Returns:
        np.ndarray: Point cloud after applying the fault model.
    """

    if faultmodel == "dirt":
        return apply_dirt(points, keep_pct=0.50)
    else:
        raise ValueError(f"Unknown fault model: {faultmodel}")

    


    

