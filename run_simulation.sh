#!/bin/bash

# Run the simulation and capture the output
output=$(python main.py)

# Check for packet loss
if echo "$output" | grep -q "Packet Loss: 0.00%"; then
  echo "Simulation successful: No packet loss detected."
  echo "$output"
  exit 0
else
  echo "Simulation failed: Packet loss detected."
  echo "$output"
  exit 1
fi