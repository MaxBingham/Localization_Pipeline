"""
Lidar Fault Analysis (lfa) package.

Main modules:
- cli: Command-line interface (lfa entry point) 
- lfa_pipeline: Core analysis pipeline with metrics computation
- load_data: KITTI dataset loading and fault model application
- fog_validation: Real fog validation against MCAP-recorded data (separate feature)

Subpackages:
- metrics: Point cloud distance metrics (Hausdorff, Chamfer, SDASN, distribution histograms)
- fog_validation: Real fog validation and MCAP comparison tools

Internal modules:
- load_data: Functions for point cloud I/O and data preparation
"""
