"""
Keyframe parsing and validation from YAML.
"""

from pathlib import Path
from typing import List, Dict, Tuple, NamedTuple
import yaml


class KeyframeSequence(NamedTuple):
    """Container for keyframe sequence information."""
    frame_pairs: List[Tuple[int, int, str]]  # List of (clean_idx, fog_idx, label)
    label: str
    is_sequence: bool  # True if this was a range, False if single frame


def _parse_index_value(value, param_name: str, max_val: int, keyframe_num: int, label: str):
    """
    Parse an index value that can be either int or [start, end].
    
    Args:
        value: Either int or list [start, end]
        param_name: 'clean_idx' or 'fog_idx' for error messages
        max_val: Maximum valid index
        keyframe_num: Keyframe number for error messages
        label: Label for error messages
    
    Returns:
        tuple: (start, end) where end is inclusive
    
    Raises:
        ValueError: If validation fails
    """
    if isinstance(value, int):
        # Single frame
        if value < 0 or value >= max_val:
            raise ValueError(
                f"Keyframe {keyframe_num} ({label}): {param_name}={value} out of bounds [0, {max_val-1}]"
            )
        return (value, value)
    
    elif isinstance(value, list):
        # Range [start, end]
        if len(value) != 2:
            raise ValueError(
                f"Keyframe {keyframe_num} ({label}): {param_name} range must have exactly 2 elements [start, end], got {len(value)}"
            )
        
        start, end = value
        
        if not isinstance(start, int) or not isinstance(end, int):
            raise ValueError(
                f"Keyframe {keyframe_num} ({label}): {param_name} range values must be integers, got {type(start).__name__}, {type(end).__name__}"
            )
        
        if start > end:
            raise ValueError(
                f"Keyframe {keyframe_num} ({label}): {param_name} range start ({start}) > end ({end})"
            )
        
        if start < 0 or end >= max_val:
            raise ValueError(
                f"Keyframe {keyframe_num} ({label}): {param_name} range [{start}, {end}] out of bounds [0, {max_val-1}]"
            )
        
        return (start, end)
    
    else:
        raise ValueError(
            f"Keyframe {keyframe_num} ({label}): {param_name} must be int or [start, end], got {type(value).__name__}"
        )


def load_keyframes(keyframe_path: Path, n_clean: int, n_fog: int) -> List[KeyframeSequence]:
    """
    Load and validate keyframes from YAML file.
    
    Supports both single frames and ranges:
    - Single: clean_idx: 50, fog_idx: 42
    - Range: clean_idx: [5, 100], fog_idx: [10, 105]
    
    For ranges, generates expanded list of frame pairs with same length.
    
    Args:
        keyframe_path: Path to keyframes.yaml
        n_clean: Number of clean frames available
        n_fog: Number of fog frames available
    
    Returns:
        List of KeyframeSequence objects, each containing:
            - frame_pairs: List of (clean_idx, fog_idx, label) tuples
            - label: Sequence label
            - is_sequence: True if range, False if single frame
    
    Raises:
        ValueError: If keyframe indices out of bounds or ranges have different lengths
    """
    if not keyframe_path.exists():
        raise FileNotFoundError(f"Keyframes file not found: {keyframe_path}")
    
    with open(keyframe_path, 'r') as f:
        data = yaml.safe_load(f)
    
    if 'keyframes' not in data:
        raise ValueError(f"keyframes.yaml must contain 'keyframes' list")
    
    sequences = []
    total_frame_pairs = 0
    
    for i, kf in enumerate(data['keyframes']):
        clean_idx = kf.get('clean_idx')
        fog_idx = kf.get('fog_idx')
        label = kf.get('label', f'keyframe_{i:03d}')
        
        if clean_idx is None or fog_idx is None:
            raise ValueError(f"Keyframe {i}: missing clean_idx or fog_idx")
        
        # Parse indices (handles both int and [start, end])
        clean_start, clean_end = _parse_index_value(clean_idx, 'clean_idx', n_clean, i, label)
        fog_start, fog_end = _parse_index_value(fog_idx, 'fog_idx', n_fog, i, label)
        
        # Calculate range lengths
        clean_len = clean_end - clean_start + 1
        fog_len = fog_end - fog_start + 1
        
        # Validate range lengths match
        if clean_len != fog_len:
            raise ValueError(
                f"Keyframe {i} ({label}): clean range length ({clean_len}) != fog range length ({fog_len}). "
                f"Ranges must have same number of frames."
            )
        
        # Generate frame pairs
        frame_pairs = []
        for offset in range(clean_len):
            c_idx = clean_start + offset
            f_idx = fog_start + offset
            pair_label = f"{label}_frame_{offset:03d}" if clean_len > 1 else label
            frame_pairs.append((c_idx, f_idx, pair_label))
        
        is_sequence = (clean_len > 1)
        sequences.append(KeyframeSequence(frame_pairs, label, is_sequence))
        total_frame_pairs += len(frame_pairs)
    
    # Print summary
    print(f"✓ Loaded {len(sequences)} keyframe sequence(s) from {keyframe_path.name}")
    print(f"  Total frame pairs: {total_frame_pairs}")
    for i, seq in enumerate(sequences):
        if seq.is_sequence:
            start_clean, start_fog = seq.frame_pairs[0][0], seq.frame_pairs[0][1]
            end_clean, end_fog = seq.frame_pairs[-1][0], seq.frame_pairs[-1][1]
            print(f"  {i+1}. SEQUENCE '{seq.label}': clean[{start_clean}:{end_clean}] → fog[{start_fog}:{end_fog}] ({len(seq.frame_pairs)} frames)")
        else:
            c, f, lbl = seq.frame_pairs[0]
            print(f"  {i+1}. SINGLE '{lbl}': clean[{c}] → fog[{f}]")
    
    return sequences
