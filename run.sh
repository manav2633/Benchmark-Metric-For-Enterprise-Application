#!/bin/bash
# run.sh - Helper script to run experiments

if [ -z "$1" ]; then
    echo "Usage: ./run.sh <scenario_json_path>"
    exit 1
fi

SCENARIO_PATH=$1

echo "Running experiment with scenario: $SCENARIO_PATH"
python -m src.coordinator --scenario "$SCENARIO_PATH"
