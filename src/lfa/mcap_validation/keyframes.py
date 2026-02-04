"""
Keyframe parsing and validation from YAML.
"""

from pathlib import Path
from typing import List, Dict, Tuple
import yaml


def load_keyframes(keyframe_path: Path, n_clean: int, n_fog: int) -> List[Tuple[int, int, str]]:
    """
    Load and validate keyframes from YAML file.
    
    Args:
        keyframe_path: Path to keyframes.yaml
        n_clean: Number of clean frames available
        n_fog: Number of fog frames available
    
    Returns:
        List of (clean_idx, fog_idx, label) tuples
    
    Raises:
        ValueError: If keyframe indices out of bounds
    """
    if not keyframe_path.exists():
        raise FileNotFoundError(f"Keyframes file not found: {keyframe_path}")
    
    with open(keyframe_path, 'r') as f:
        data = yaml.safe_load(f)
    
    if 'keyframes' not in data:
        raise ValueError(f"keyframes.yaml must contain 'keyframes' list")
    
    keyframes = []
    for i, kf in enumerate(data['keyframes']):
        clean_idx = kf.get('clean_idx')
        fog_idx = kf.get('fog_idx')
        label = kf.get('label', f'keyframe_{i:03d}')
        
        if clean_idx is None or fog_idx is None:
            raise ValueError(f"Keyframe {i}: missing clean_idx or fog_idx")
        
        # Validate bounds
        if clean_idx < 0 or clean_idx >= n_clean:
            raise ValueError(
                f"Keyframe {i} ({label}): clean_idx={clean_idx} out of bounds [0, {n_clean-1}]"
            )
        
        if fog_idx < 0 or fog_idx >= n_fog:
            raise ValueError(
                f"Keyframe {i} ({label}): fog_idx={fog_idx} out of bounds [0, {n_fog-1}]"
            )
        
        keyframes.append((clean_idx, fog_idx, label))
    
    print(f"✓ Loaded {len(keyframes)} keyframes from {keyframe_path.name}")
    for i, (c, f, lbl) in enumerate(keyframes):
        print(f"  {i+1}. clean[{c}] → fog[{f}] ({lbl})")
    
    return keyframes
