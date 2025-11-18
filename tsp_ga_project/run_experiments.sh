#!/bin/bash

# Run Experiments Script
# Executes parameter sweep experiments for TSP GA

echo "=========================================="
echo "TSP GA Parameter Sweep Experiments"
echo "=========================================="
echo ""

# Change to src directory
cd "$(dirname "$0")/src" || exit 1

echo "Running parameter sweep..."
echo "This will take several minutes..."
echo ""

# Run the experiments
python experiments.py

echo ""
echo "=========================================="
echo "Experiments completed!"
echo "=========================================="
echo "Check results/ directory for output"
echo ""
