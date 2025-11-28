import logging
from typing import List
from src.models import Scenario, ScenarioResult

logger = logging.getLogger(__name__)

class Engine:
    """Executes research scenarios."""
    
    def __init__(self):
        self.results: List[ScenarioResult] = []

    def run_scenario(self, scenario: Scenario) -> ScenarioResult:
        """Run a single scenario."""
        logger.info(f"Running scenario: {scenario.name} ({scenario.id})")
        
        try:
            # Placeholder for actual logic
            # In a real application, this would use scenario.parameters
            result_data = {
                "processed_a": scenario.parameters.param_a * 2,
                "processed_b": scenario.parameters.param_b.upper()
            }
            
            return ScenarioResult(
                scenario_id=scenario.id,
                status="success",
                output=result_data
            )
        except Exception as e:
            logger.error(f"Error running scenario {scenario.id}: {e}")
            return ScenarioResult(
                scenario_id=scenario.id,
                status="error",
                output={},
                error=str(e)
            )

    def run_all(self, scenarios: List[Scenario]) -> List[ScenarioResult]:
        """Run a list of scenarios."""
        for scenario in scenarios:
            result = self.run_scenario(scenario)
            self.results.append(result)
        return self.results
