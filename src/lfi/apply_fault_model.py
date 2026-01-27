from pathlib import Path
import numpy as np
from lfi.fault_models.dirt import apply_dirt
# Import both the simulator classes and the convenience functions.
from lfi.fault_models.FOG_Injector import FogSimulator
from lfi.fault_models.RAIN_Injection import RainSimulator


_SIM_CACHE = {
    "fog": None,  # FogSimulator instance or None
    "rain": None,  # RainSimulator instance or None
}


def apply_fault_model(points: np.ndarray, faultmodel: str, visibility: float = 0.1, rain_rate: float = 10.0) -> np.ndarray:
    """
    Applies a fault model to the point cloud by randomly removing points. Chooses python files based in lfi/fault_models/
    Args:
        points (np.ndarray): Input point cloud of shape (N, 3).
        faultmodel (str): The fault model to apply. 
    Returns:
        np.ndarray: Point cloud after applying the fault model.
    """

    # Treat explicit 'None' (string) or None as no-op
    if faultmodel is None or (isinstance(faultmodel, str) and faultmodel.lower() == "none"):
        return points

    if faultmodel == "dirt":
        return apply_dirt(points, keep_pct=0.50)

    if faultmodel == "fog":
        if _SIM_CACHE["fog"] is None or _SIM_CACHE["fog"].V != visibility:
            _SIM_CACHE["fog"] = FogSimulator(visibility)
        return _SIM_CACHE["fog"].apply_noise_fog(points)

    if faultmodel == "rain":
        if _SIM_CACHE["rain"] is None or _SIM_CACHE["rain"].R != rain_rate:
            _SIM_CACHE["rain"] = RainSimulator(rain_rate)
        return _SIM_CACHE["rain"].apply_noise_rain(points)
    else:
        raise ValueError(f"Unknown fault model: {faultmodel}")

    


    

