"""
Helper tool for interactive keyframe selection from MCAP files.

⚠️ DEPRECATED: This interactive GUI tool is no longer needed for timestamp-based selection.

RECOMMENDED WORKFLOW:
1. Manually identify matching landmarks in your MCAP files (e.g., via rosbag play or visualization tools)
2. Note the timestamp when each landmark appears in BOTH the clean and fog recordings
3. Create a keyframes.yaml file with timestamp pairs:
   
   keyframes:
     - clean_time: 8.129      # Time when landmark visible in clean MCAP
       fog_time: 28.376       # Time when same landmark visible in fog MCAP
       label: highway_entrance
   
   See keyframes_example.yaml for complete format

4. Run validation pipeline with the timestamp-based keyframes.yaml

This GUI tool can still be used for legacy index-based selection if needed.

Displays synchronized bird's-eye views and allows user to pick matching landmarks.
"""

import argparse
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, TextBox
import yaml

from lfa.mcap_validation.recording.loader import McapLoader


class KeyframeSelector:
    def __init__(self, clean_frames, fog_frames):
        self.clean_frames = clean_frames
        self.fog_frames = fog_frames
        self.clean_idx = 0
        self.fog_idx = 0
        self.keyframes = []
        
        # Setup figure
        self.fig, (self.ax_clean, self.ax_fog) = plt.subplots(1, 2, figsize=(16, 8))
        self.fig.suptitle('Keyframe Selection Tool', fontsize=14)
        
        # Add controls
        self._add_controls()
        
        # Initial render
        self.update_display()
    
    def _add_controls(self):
        """Add navigation buttons and input boxes."""
        # Clean frame controls
        ax_clean_prev = plt.axes([0.1, 0.02, 0.08, 0.04])
        ax_clean_next = plt.axes([0.19, 0.02, 0.08, 0.04])
        ax_clean_text = plt.axes([0.28, 0.02, 0.1, 0.04])
        
        self.btn_clean_prev = Button(ax_clean_prev, 'Prev Clean')
        self.btn_clean_next = Button(ax_clean_next, 'Next Clean')
        self.txt_clean = TextBox(ax_clean_text, 'Clean:', initial=str(self.clean_idx))
        
        self.btn_clean_prev.on_clicked(lambda e: self.navigate_clean(-1))
        self.btn_clean_next.on_clicked(lambda e: self.navigate_clean(1))
        self.txt_clean.on_submit(self.jump_clean)
        
        # Fog frame controls
        ax_fog_prev = plt.axes([0.52, 0.02, 0.08, 0.04])
        ax_fog_next = plt.axes([0.61, 0.02, 0.08, 0.04])
        ax_fog_text = plt.axes([0.70, 0.02, 0.1, 0.04])
        
        self.btn_fog_prev = Button(ax_fog_prev, 'Prev Fog')
        self.btn_fog_next = Button(ax_fog_next, 'Next Fog')
        self.txt_fog = TextBox(ax_fog_text, 'Fog:', initial=str(self.fog_idx))
        
        self.btn_fog_prev.on_clicked(lambda e: self.navigate_fog(-1))
        self.btn_fog_next.on_clicked(lambda e: self.navigate_fog(1))
        self.txt_fog.on_submit(self.jump_fog)
        
        # Add keyframe button
        ax_add = plt.axes([0.40, 0.02, 0.1, 0.04])
        self.btn_add = Button(ax_add, 'Add Keyframe', color='green')
        self.btn_add.on_clicked(self.add_keyframe)
        
        # Save button
        ax_save = plt.axes([0.82, 0.02, 0.08, 0.04])
        self.btn_save = Button(ax_save, 'Save YAML', color='orange')
        self.btn_save.on_clicked(self.save_yaml)
    
    def navigate_clean(self, delta):
        self.clean_idx = np.clip(self.clean_idx + delta, 0, len(self.clean_frames) - 1)
        self.txt_clean.set_val(str(self.clean_idx))
        self.update_display()
    
    def navigate_fog(self, delta):
        self.fog_idx = np.clip(self.fog_idx + delta, 0, len(self.fog_frames) - 1)
        self.txt_fog.set_val(str(self.fog_idx))
        self.update_display()
    
    def jump_clean(self, text):
        try:
            idx = int(text)
            self.clean_idx = np.clip(idx, 0, len(self.clean_frames) - 1)
            self.update_display()
        except ValueError:
            pass
    
    def jump_fog(self, text):
        try:
            idx = int(text)
            self.fog_idx = np.clip(idx, 0, len(self.fog_frames) - 1)
            self.update_display()
        except ValueError:
            pass
    
    def update_display(self):
        """Render current frames."""
        # Clear axes
        self.ax_clean.clear()
        self.ax_fog.clear()
        
        # Get current frames
        clean_xyz = self.clean_frames[self.clean_idx]['xyz']
        fog_xyz = self.fog_frames[self.fog_idx]['xyz']
        
        # Plot clean (XY projection)
        self.ax_clean.scatter(clean_xyz[:, 0], clean_xyz[:, 1], c='blue', s=1, alpha=0.5)
        self.ax_clean.set_title(f'Clean Frame {self.clean_idx}/{len(self.clean_frames)-1}')
        self.ax_clean.set_xlabel('X (m)')
        self.ax_clean.set_ylabel('Y (m)')
        self.ax_clean.axis('equal')
        self.ax_clean.grid(True, alpha=0.3)
        
        # Plot fog
        self.ax_fog.scatter(fog_xyz[:, 0], fog_xyz[:, 1], c='red', s=1, alpha=0.5)
        self.ax_fog.set_title(f'Fog Frame {self.fog_idx}/{len(self.fog_frames)-1}')
        self.ax_fog.set_xlabel('X (m)')
        self.ax_fog.set_ylabel('Y (m)')
        self.ax_fog.axis('equal')
        self.ax_fog.grid(True, alpha=0.3)
        
        # Show keyframes list
        keyframe_text = f"Keyframes: {len(self.keyframes)}"
        self.fig.text(0.5, 0.95, keyframe_text, ha='center', fontsize=12, color='green')
        
        plt.draw()
    
    def add_keyframe(self, event):
        """Add current pair as keyframe."""
        label = f"kf_{len(self.keyframes):03d}"
        self.keyframes.append({
            'clean_idx': self.clean_idx,
            'fog_idx': self.fog_idx,
            'label': label
        })
        print(f"✓ Added keyframe: clean[{self.clean_idx}] → fog[{self.fog_idx}] ({label})")
        self.update_display()
    
    def save_yaml(self, event):
        """Save keyframes to YAML."""
        output_path = Path('keyframes.yaml')
        
        with open(output_path, 'w') as f:
            yaml.dump({'keyframes': self.keyframes}, f, default_flow_style=False)
        
        print(f"\n✅ Saved {len(self.keyframes)} keyframes to {output_path}")
        print("\nGenerated keyframes.yaml:")
        print("-" * 60)
        with open(output_path, 'r') as f:
            print(f.read())
        print("-" * 60)
    
    def show(self):
        plt.show()


def main():
    parser = argparse.ArgumentParser(description='Interactive keyframe selection tool')
    parser.add_argument('--clean', type=Path, required=True, help='Clean reference MCAP')
    parser.add_argument('--fog', type=Path, required=True, help='Real fog MCAP')
    parser.add_argument('--topic', type=str, default='/sensing/lidar/concatenated/pointcloud')
    
    args = parser.parse_args()
    
    print("Loading clean MCAP...")
    clean_loader = McapLoader(args.clean, args.topic)
    clean_frames = clean_loader.load_all_frames()
    
    print("Loading fog MCAP...")
    fog_loader = McapLoader(args.fog, args.topic)
    fog_frames = fog_loader.load_all_frames()
    
    print("\n" + "=" * 60)
    print("KEYFRAME SELECTION TOOL")
    print("=" * 60)
    print("Instructions:")
    print("  1. Navigate clean/fog frames using Prev/Next buttons")
    print("  2. Find matching landmarks (buildings, trees, etc.)")
    print("  3. Click 'Add Keyframe' when aligned")
    print("  4. Repeat 15-30 times across the sequences")
    print("  5. Click 'Save YAML' to export keyframes.yaml")
    print("=" * 60 + "\n")
    
    selector = KeyframeSelector(clean_frames, fog_frames)
    selector.show()


if __name__ == '__main__':
    main()
