import pytest
from src.models import Scenario, ScenarioParameters
from src.engine import Engine

def test_run_scenario_success():
    """Test successful scenario execution."""
    scenario = Scenario(
        id="test_001",
        name="Test Scenario",
        parameters=ScenarioParameters(param_a=5, param_b="foo")
    )
    
    engine = Engine()
    result = engine.run_scenario(scenario)
    
    assert result.scenario_id == "test_001"
    assert result.status == "success"
    assert result.output["processed_a"] == 10
    assert result.output["processed_b"] == "FOO"
    assert result.error is None

def test_run_all_scenarios():
    """Test running multiple scenarios."""
    scenarios = [
        Scenario(
            id="test_001",
            name="Test 1",
            parameters=ScenarioParameters(param_a=1, param_b="a")
        ),
        Scenario(
            id="test_002",
            name="Test 2",
            parameters=ScenarioParameters(param_a=2, param_b="b")
        )
    ]
    
    engine = Engine()
    results = engine.run_all(scenarios)
    
    assert len(results) == 2
    assert results[0].scenario_id == "test_001"
    assert results[1].scenario_id == "test_002"
