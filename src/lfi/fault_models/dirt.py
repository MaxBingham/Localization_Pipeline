import numpy as np

def apply_dirt(points: np.ndarray) -> np.ndarray:
    """Applies a dirt fault model to the point cloud by randomly removing points."""

    keep_pct = 0.20  # Keep 20% of the points

    N = points.shape[0]
    keep_idx = np.random.choice(N, size=int(keep_pct * N), replace=False)
    points_reduced = points[keep_idx]

    return points_reduced