# Enterprise MAS Bench

## Overview
Enterprise MAS Bench is a comprehensive benchmarking framework for evaluating Multi-Agent Systems (MAS) in enterprise scenarios. It supports various agent frameworks like LangGraph and CrewAI, and provides tools for simulating disruptions and evaluating performance.

## Features
- **Multi-Framework Support**: Adapters for LangGraph, CrewAI, and custom agents.
- **Realistic Scenarios**: Pre-defined enterprise scenarios (Procurement, IT Support, Logistics).
- **Disruption Simulation**: Test system resilience against API failures, delays, and data errors.
- **Detailed Evaluation**: Metrics for success rate, cost, latency, and token usage.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-org/enterprise-mas-bench.git
   cd enterprise-mas-bench
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running an Experiment
Use the provided shell script to run a specific scenario:
```bash
./run.sh experiments/examples/p1_procurement.json
```

### Running with Docker
Build and run the container:
```bash
docker build -t mas-bench .
docker run -v $(pwd)/experiments:/app/experiments mas-bench ./run.sh experiments/examples/p1_procurement.json
```

## Project Structure
- `src/`: Core framework code.
- `src/adapters/`: Framework-specific agent adapters.
- `experiments/`: Scenario definitions and results.
- `notebooks/`: Analysis tools.
