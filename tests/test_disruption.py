import pytest
from src.disruption import DisruptionSimulator
from src.scenario import DisruptionConfig
from src.agent import BaseAgent

class MockAgent(BaseAgent):
    def observe(self, state): return {}
    def plan(self, obs): return ""
    def act(self, plan, env): return {}
    def communicate(self, msg): return ""
    def reset(self): pass

def test_disruption_probability():
    """Test that disruptions trigger based on probability."""
    config = DisruptionConfig(type="vendor_delay", probability=1.0, params={"duration": 5})
    sim = DisruptionSimulator([config], seed=42)
    
    env = {}
    events = sim.check_and_apply(1, env, {})
    
    assert len(events) == 1
    assert "delayed by 5" in events[0]
    assert env["vendor_delay"] == 5

def test_agent_unresponsive():
    """Test marking an agent as unresponsive."""
    config = DisruptionConfig(type="agent_unresponsive", probability=1.0, target_agent="A1")
    sim = DisruptionSimulator([config], seed=42)
    
    agent = MockAgent("A1", "R", "G", [])
    agents = {"A1": agent}
    
    sim.check_and_apply(1, {}, agents)
    
    assert getattr(agent, "is_unresponsive", False) == True

def test_missing_logs():
    """Test log corruption."""
    config = DisruptionConfig(type="missing_logs", probability=1.0)
    sim = DisruptionSimulator([config], seed=42)
    
    env = {"ticket": "Important Data"}
    sim.check_and_apply(1, env, {})
    
    assert "CORRUPTED" in env["ticket"]
