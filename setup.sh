#!/bin/bash

# Setup script for lidar-fault-localization

set -e

echo "Setting up lidar-fault-localization..."

# Check if Python 3.10+ is available
if ! command -v python3 &> /dev/null; then
    echo "Python3 not found. Please install Python 3.10 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
if python3 -c 'import sys; exit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Python $PYTHON_VERSION found."
else
    echo "Python $PYTHON_VERSION is too old. Need Python 3.10+."
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install the project
echo "Installing project dependencies..."
pip install -e .

# Setup KISS-ICP
echo "Setting up KISS-ICP..."
if [ ! -d "external/kiss-icp" ]; then
    echo "Cloning KISS-ICP..."
    git clone https://github.com/PRBonn/kiss-icp.git external/kiss-icp
fi

cd external/kiss-icp
pip install -e python
cd ../..

echo "Setup complete!"
echo "Activate the environment with: source venv/bin/activate"
echo "Run the pipeline with: lfl_pipeline --help"