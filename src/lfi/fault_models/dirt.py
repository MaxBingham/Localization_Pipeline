import numpy as np

def apply_dirt(points: np.ndarray, keep_pct: float = 0.50) -> np.ndarray:
    """Removes random points and adds Gaussian noise."""

    N = points.shape[0]
    keep_idx = np.random.choice(N, size=int(keep_pct * N), replace=False)
    points_reduced = points[keep_idx]

    # Gaussian noise: mean = 0.1 m, std = 0.07 m
    noise = np.random.normal(
        loc=0.1,
        scale=0.07,
        size=points_reduced.shape
    )

    return points_reduced + noise