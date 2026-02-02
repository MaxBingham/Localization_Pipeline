"""
MCAP data loading utilities for real LiDAR fog validation.
"""

import struct
from pathlib import Path
from typing import List, Dict

import numpy as np

try:
    from mcap.reader import make_reader
    from mcap_ros2.decoder import DecoderFactory
except ImportError:
    raise ImportError("Install mcap support: pip install mcap mcap-ros2-support")


def load_mcap_frames(mcap_path: Path, topic_name: str = None) -> List[Dict]:
    """
    Load all PointCloud2 messages from MCAP file.
    
    :param mcap_path: Path to MCAP file
    :param topic_name: Optional topic name filter
    :return: List of frame dicts with xyz, intensity, timestamp
    """
    frames = []
    
    with open(mcap_path, "rb") as f:
        reader = make_reader(f, decoder_factories=[DecoderFactory()])
        
        for schema, channel, message, ros_msg in reader.iter_decoded_messages():
            if topic_name and channel.topic != topic_name:
                continue
            
            if not hasattr(ros_msg, 'data') or not hasattr(ros_msg, 'fields'):
                continue
            
            # Parse PointCloud2 fields by name
            field_map = {field.name: (field.offset, field.datatype) for field in ros_msg.fields}
            
            if 'x' not in field_map or 'y' not in field_map or 'z' not in field_map:
                raise ValueError(f"Missing xyz fields in {mcap_path}")
            
            point_step = ros_msg.point_step
            n_points = len(ros_msg.data) // point_step
            
            # Extract xyz
            xyz = np.zeros((n_points, 3), dtype=np.float32)
            for i, axis in enumerate(['x', 'y', 'z']):
                offset, dtype = field_map[axis]
                for j in range(n_points):
                    start = j * point_step + offset
                    xyz[j, i] = struct.unpack('f', ros_msg.data[start:start+4])[0]
            
            # Extract intensity if available
            intensity = None
            if 'intensity' in field_map:
                offset, dtype = field_map['intensity']
                intensity = np.zeros(n_points, dtype=np.float32)
                for j in range(n_points):
                    start = j * point_step + offset
                    intensity[j] = struct.unpack('f', ros_msg.data[start:start+4])[0]
            
            timestamp = message.log_time / 1e9  # nanoseconds to seconds
            
            frames.append({
                'xyz': xyz,
                'intensity': intensity,
                'timestamp': timestamp
            })
    
    return frames


def load_directory(directory: Path, topic_name: str = None) -> List[Dict]:
    """
    Load all MCAP files from directory.
    
    :param directory: Directory containing MCAP files
    :param topic_name: Optional topic name filter
    :return: List of all frames from all MCAP files
    """
    mcap_files = sorted(directory.glob("*.mcap"))
    
    if not mcap_files:
        raise FileNotFoundError(f"No MCAP files found in {directory}")
    
    all_frames = []
    for mcap_file in mcap_files:
        frames = load_mcap_frames(mcap_file, topic_name)
        all_frames.extend(frames)
    
    print(f"Loaded {len(all_frames)} frames from {len(mcap_files)} MCAP files in {directory}")
    return all_frames
