import argparse
import logging
import json
import os
from datetime import datetime
from src.scenario import Scenario
from src.coordinator import Coordinator

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def main():
    setup_logging()
    logger = logging.getLogger("ExperimentRunner")

    parser = argparse.ArgumentParser(description="Run an Enterprise MAS Benchmark Experiment")
    parser.add_argument("--scenario", required=True, help="Path to scenario JSON file")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for determinism")
    parser.add_argument("--mode", default="synchronous", choices=["synchronous", "async_queue"], help="Execution mode")
    parser.add_argument("--output_dir", default="results", help="Directory to save results")
    
    args = parser.parse_args()

    try:
        # 1. Load Scenario
        logger.info(f"Loading scenario from {args.scenario}")
        scenario = Scenario.load(args.scenario)
        
        # 2. Sample Instance (Deterministic expansion)
        scenario_instance = scenario.sample_instance(args.seed)
        logger.info(f"Initialized scenario instance: {scenario_instance.name} (ID: {scenario_instance.id})")

        # 3. Initialize Coordinator
        coordinator = Coordinator(scenario_instance, seed=args.seed)

        # 4. Run Experiment
        start_time = datetime.now()
        history = coordinator.run(mode=args.mode)
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        # 5. Save Results
        os.makedirs(args.output_dir, exist_ok=True)
        timestamp = start_time.strftime("%Y%m%d_%H%M%S")
        filename = f"{scenario_instance.id}_{timestamp}.json"
        output_path = os.path.join(args.output_dir, filename)

        result_data = {
            "scenario_id": scenario_instance.id,
            "seed": args.seed,
            "mode": args.mode,
            "duration_seconds": duration,
            "steps_completed": len(history),
            "history": history
        }

        with open(output_path, "w") as f:
            json.dump(result_data, f, indent=2, default=str)
        
        logger.info(f"Results saved to {output_path}")

    except Exception as e:
        logger.error(f"Experiment failed: {e}", exc_info=True)
        exit(1)

if __name__ == "__main__":
    main()
