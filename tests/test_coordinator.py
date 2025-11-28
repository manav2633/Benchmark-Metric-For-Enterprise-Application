import pytest
import os
import json
from src.coordinator import Coordinator
from src.scenario import Scenario, AgentConfig
from src.agent import BaseAgent

class MockAgent(BaseAgent):
    def observe(self, state): return {}
    def plan(self, obs): return "act"
    def act(self, plan, env): return {"status": "done"}
    def communicate(self, msg): return "ack"
    def reset(self): pass

def test_coordinator_registration():
    """Test agent registration."""
    scenario = Scenario(
        id="test", name="Test", description="D",
        agents=[AgentConfig(name="A1", role="R", goal="G")],
        disruptions=[]
    )
    coord = Coordinator(scenario)
    assert "A1" in coord.agents
    assert len(coord.agents) == 1

def test_coordinator_run_synchronous():
    """Test synchronous run loop."""
    scenario = Scenario(
        id="test_run", name="Test Run", description="D",
        agents=[AgentConfig(name="Buyer", role="Procurement", goal="Buy")], # Triggers HeuristicProcurementAgent
        max_steps=2,
        disruptions=[]
    )
    coord = Coordinator(scenario)
    history = coord.run(mode="synchronous")
    
    assert len(history) == 2
    assert history[0]["step"] == 1
    assert "Buyer" in history[0]["results"]

def test_env_state_update():
    """Test environment state updates from agent actions."""
    scenario = Scenario(
        id="test_env", name="Test Env", description="D",
        agents=[AgentConfig(name="Buyer", role="Procurement", goal="Buy")],
        max_steps=1,
        disruptions=[]
    )
    coord = Coordinator(scenario)
    
    # Pre-seed env to trigger agent action
    coord.env_state["market_price"] = 100
    
    coord.run()
    
    # HeuristicProcurementAgent makes an offer -> updates last_offer in env
    assert "last_offer" in coord.env_state
    assert coord.env_state["last_offer"] == 80 # Default aggressive offer
