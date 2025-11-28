import pytest
from src.evaluator import Evaluator

def test_evaluate_run_basic():
    """Test basic metric calculation."""
    results = {
        "duration_seconds": 10.0,
        "history": [
            {"results": {"A1": {"action": "move"}}},
            {"results": {"A1": {"action": "wait"}}}
        ]
    }
    scenario = {
        "max_steps": 5,
        "metadata": {"optimal_steps": 2}
    }
    
    evaluator = Evaluator()
    metrics = evaluator.evaluate_run(results, scenario)
    
    assert metrics["task_success_score"] == 1.0 # < max_steps
    assert metrics["planning_optimality"] == 1.0 # == optimal
    assert metrics["coordination_efficiency"] == 1.0 # All actions successful
    assert metrics["computational_cost"] == 10.0

def test_evaluate_run_failure():
    """Test metrics for a failed/suboptimal run."""
    results = {
        "duration_seconds": 20.0,
        "history": [
            {"results": {"A1": {"action": "move"}}},
            {"results": {"A1": {"error": "crash"}}},
            {"results": {"A1": {"action": "wait"}}}
        ]
    }
    scenario = {
        "max_steps": 3, # Reached max steps
        "metadata": {"optimal_steps": 1}
    }
    
    evaluator = Evaluator()
    metrics = evaluator.evaluate_run(results, scenario)
    
    assert metrics["task_success_score"] == 0.5 # Reached max steps
    assert metrics["planning_optimality"] < 1.0 # 3 steps vs 1 optimal
    assert metrics["coordination_efficiency"] < 1.0 # 1 error out of 3 actions

def test_disruption_recovery():
    """Test disruption recovery score."""
    results = {
        "history": [
            {"results": {"events": ["disruption"]}},
            {"results": {"A1": {"action": "recover"}}},
            {"results": {"A1": {"action": "recover"}}},
            {"results": {"A1": {"action": "done"}}}
        ]
    }
    scenario = {}
    
    evaluator = Evaluator()
    metrics = evaluator.evaluate_run(results, scenario)
    
    assert metrics["disruption_recovery_score"] == 1.0 # 3 steps after disruption
