import argparse
import json
import logging
import os
from src.evaluator import Evaluator

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def main():
    setup_logging()
    logger = logging.getLogger("EvaluatorCLI")

    parser = argparse.ArgumentParser(description="Evaluate Enterprise MAS Benchmark Run")
    parser.add_argument("results_path", help="Path to results JSON file")
    parser.add_argument("scenario_path", help="Path to scenario JSON file")
    
    args = parser.parse_args()

    try:
        # Load data
        with open(args.results_path, 'r') as f:
            results = json.load(f)
        
        with open(args.scenario_path, 'r') as f:
            scenario_data = json.load(f)

        # Evaluate
        evaluator = Evaluator()
        metrics = evaluator.evaluate_run(results, scenario_data)
        
        # Save metrics
        base_name = os.path.splitext(os.path.basename(args.results_path))[0]
        output_dir = os.path.dirname(args.results_path)
        output_path = os.path.join(output_dir, f"{base_name}_metrics.json")
        
        with open(output_path, 'w') as f:
            json.dump(metrics, f, indent=2)
            
        logger.info(f"Metrics saved to {output_path}")
        print(json.dumps(metrics, indent=2))

    except Exception as e:
        logger.error(f"Evaluation failed: {e}", exc_info=True)
        exit(1)

if __name__ == "__main__":
    main()
