import pytest
import json
from src.scenario import Scenario

def test_load_valid_scenario(tmp_path):
    """Test loading a valid scenario."""
    data = {
        "id": "test_valid",
        "name": "Valid Scenario",
        "description": "Test",
        "agents": [{"name": "A1", "role": "R1", "goal": "G1"}],
        "tasks": [{"id": "t1", "description": "d1", "assigned_to": "A1"}]
    }
    p = tmp_path / "valid.json"
    with open(p, "w") as f:
        json.dump(data, f)
    
    s = Scenario.load(str(p))
    s.validate()
    assert s.id == "test_valid"

def test_load_invalid_schema(tmp_path):
    """Test loading a scenario with missing required fields."""
    data = {
        "id": "test_invalid",
        # Missing name, description, agents
    }
    p = tmp_path / "invalid.json"
    with open(p, "w") as f:
        json.dump(data, f)
    
    with pytest.raises(Exception): # Pydantic raises ValidationError
        Scenario.load(str(p))

def test_validate_logic(tmp_path):
    """Test logical validation (e.g. unknown agent assignment)."""
    data = {
        "id": "test_logic",
        "name": "Logic Test",
        "description": "Test",
        "agents": [{"name": "A1", "role": "R1", "goal": "G1"}],
        "tasks": [{"id": "t1", "description": "d1", "assigned_to": "UNKNOWN_AGENT"}]
    }
    p = tmp_path / "logic.json"
    with open(p, "w") as f:
        json.dump(data, f)
    
    s = Scenario.load(str(p))
    with pytest.raises(ValueError, match="unknown agent"):
        s.validate()

def test_deterministic_sampling(tmp_path):
    """Test that sample_instance produces deterministic results with seed."""
    data = {
        "id": "test_sample",
        "name": "Sample Test",
        "description": "Test",
        "metadata": {"agent_multiplier": 2},
        "agents": [{"name": "A1", "role": "R1", "goal": "G1"}],
        "disruptions": [{"type": "d1", "probability": 0.5}]
    }
    p = tmp_path / "sample.json"
    with open(p, "w") as f:
        json.dump(data, f)
    
    s = Scenario.load(str(p))
    
    # Same seed -> same result
    s1 = s.sample_instance(seed=42)
    s2 = s.sample_instance(seed=42)
    
    assert len(s1.agents) == 2 # Multiplier applied
    assert s1.agents[0].name == "A1_1"
    assert s1.disruptions[0].probability == s2.disruptions[0].probability
    
    # Different seed -> likely different result (probability noise)
    s3 = s.sample_instance(seed=999)
    assert s1.disruptions[0].probability != s3.disruptions[0].probability
