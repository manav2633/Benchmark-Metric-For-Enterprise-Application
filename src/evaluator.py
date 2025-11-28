from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class Evaluator:
    """Calculates metrics for the scenario run."""

    def evaluate_run(self, results: Dict[str, Any], scenario_data: Dict[str, Any]) -> Dict[str, Any]:
        """Compute metrics based on execution history."""
        metrics = {
            "task_success_score": self._calc_success_score(results, scenario_data),
            "planning_optimality": self._calc_planning_optimality(results, scenario_data),
            "coordination_efficiency": self._calc_coordination_efficiency(results),
            "communication_overhead": self._calc_communication_overhead(results),
            "disruption_recovery_score": self._calc_disruption_recovery(results),
            "consistency_score": self._calc_consistency(results),
            "computational_cost": self._calc_computational_cost(results)
        }
        return metrics

    def _calc_success_score(self, results: Dict[str, Any], scenario_data: Dict[str, Any]) -> float:
        """
        Score 0.0 to 1.0 based on completion.
        Simple heuristic: if max_steps reached without explicit success signal, assume partial or failure.
        Real logic would check specific goal states defined in scenario.
        """
        history = results.get("history", [])
        max_steps = scenario_data.get("max_steps", 100)
        
        # If we stopped early, it might be success (if logic in Coordinator handles it)
        # But currently Coordinator runs until max_steps unless check_completion returns True
        # Let's assume if we used fewer than max_steps, we succeeded.
        if len(history) < max_steps:
            return 1.0
        
        # Otherwise, check if the last step implies success (placeholder)
        # In a real system, we'd check `results['success']` or similar
        return 0.5 # Ambiguous outcome

    def _calc_planning_optimality(self, results: Dict[str, Any], scenario_data: Dict[str, Any]) -> float:
        """
        Compare steps taken vs optimal steps.
        """
        history = results.get("history", [])
        steps_taken = len(history)
        # Metadata might contain 'optimal_steps'
        optimal = scenario_data.get("metadata", {}).get("optimal_steps", steps_taken)
        
        if steps_taken <= optimal:
            return 1.0
        
        # Decay score as steps exceed optimal
        return max(0.0, optimal / steps_taken)

    def _calc_coordination_efficiency(self, results: Dict[str, Any]) -> float:
        """
        Ratio of successful actions to total agent steps.
        """
        history = results.get("history", [])
        total_actions = 0
        successful_actions = 0
        
        for step in history:
            step_results = step.get("results", {})
            for agent_name, output in step_results.items():
                if agent_name == "events": continue
                total_actions += 1
                # Assume success if no error
                if "error" not in output and output.get("status") != "unresponsive":
                    successful_actions += 1
                    
        if total_actions == 0: return 0.0
        return successful_actions / total_actions

    def _calc_communication_overhead(self, results: Dict[str, Any]) -> int:
        """
        Count of messages exchanged (placeholder).
        Currently we don't explicitly track messages in history separate from actions.
        We'll count total actions as a proxy for now, or 0 if no explicit comms.
        """
        # TODO: Parse logs for "communicate" actions
        return 0

    def _calc_disruption_recovery(self, results: Dict[str, Any]) -> float:
        """
        Score based on performance after disruption events.
        """
        history = results.get("history", [])
        disruption_steps = []
        
        for i, step in enumerate(history):
            if "events" in step.get("results", {}):
                disruption_steps.append(i)
        
        if not disruption_steps:
            return 1.0 # No disruptions to recover from
            
        # Check if system continued to function (didn't crash or stall)
        # Simple metric: did we continue for at least 3 steps after last disruption?
        last_disruption = disruption_steps[-1]
        steps_after = len(history) - 1 - last_disruption
        
        if steps_after >= 3:
            return 1.0
        return max(0.0, steps_after / 3.0)

    def _calc_consistency(self, results: Dict[str, Any]) -> str:
        """
        Placeholder for consistency across multiple runs.
        """
        return "N/A"

    def _calc_computational_cost(self, results: Dict[str, Any]) -> float:
        """
        Based on duration.
        """
        return results.get("duration_seconds", 0.0)
