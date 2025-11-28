import json
import logging
import sys
from pathlib import Path
from typing import List

from src.config import Config
from src.models import Scenario
from src.engine import Engine

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if Config.DEBUG else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_scenarios(path: str) -> List[Scenario]:
    """Load scenarios from a JSON file."""
    try:
        with open(path, 'r') as f:
            data = json.load(f)
        return [Scenario(**item) for item in data]
    except Exception as e:
        logger.error(f"Failed to load scenarios from {path}: {e}")
        sys.exit(1)

def save_results(results: list, path: str):
    """Save results to a JSON file."""
    try:
        with open(path, 'w') as f:
            json.dump([r.model_dump() for r in results], f, indent=2)
        logger.info(f"Results saved to {path}")
    except Exception as e:
        logger.error(f"Failed to save results to {path}: {e}")

def main():
    """Main entry point."""
    logger.info("Starting Research Project Engine")
    
    scenarios_path = "scenarios.json"
    results_path = "results.json"
    
    # Load scenarios
    scenarios = load_scenarios(scenarios_path)
    logger.info(f"Loaded {len(scenarios)} scenarios")
    
    # Run engine
    engine = Engine()
    results = engine.run_all(scenarios)
    
    # Save results
    save_results(results, results_path)
    logger.info("Execution complete")

if __name__ == "__main__":
    main()
