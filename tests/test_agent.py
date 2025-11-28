import pytest
from src.agent import HeuristicProcurementAgent, HeuristicRoutingAgent, HeuristicSupportAgent

def test_procurement_agent():
    """Test procurement agent negotiation logic."""
    agent = HeuristicProcurementAgent("Buyer", "Procurement", "Buy cheap", [])
    
    # Initial offer
    res1 = agent.step({"market_price": 100})
    assert res1["action"] == "offer"
    assert res1["amount"] == 80 # Aggressive default
    
    # Counter offer
    res2 = agent.step({"market_price": 100, "last_offer": 90})
    assert res2["action"] == "offer"
    assert res2["amount"] == 85 # 80 + 5
    
    # Check logging
    assert len(agent.logs) == 2
    assert agent.logs[0].plan == "make_initial_offer"

def test_routing_agent():
    """Test routing agent movement."""
    agent = HeuristicRoutingAgent("Driver", "Logistics", "Deliver", [])
    
    res = agent.step({"destination": "Hub_B"})
    assert res["action"] == "move"
    assert res["new_location"] == "Hub_B"
    assert agent.current_location == "Hub_B"

def test_support_agent():
    """Test support agent classification."""
    agent = HeuristicSupportAgent("Support", "IT", "Fix", [])
    
    # Password issue
    res1 = agent.step({"ticket": "I forgot my password"})
    assert res1["action"] == "resolve"
    assert "Password" in res1["solution"]
    
    # Unknown issue
    res2 = agent.step({"ticket": "My coffee is cold"})
    assert res2["action"] == "escalate"

def test_agent_reset():
    """Test agent reset clears logs and state."""
    agent = HeuristicProcurementAgent("Buyer", "Procurement", "Buy cheap", [])
    agent.step({})
    assert len(agent.logs) == 1
    
    agent.reset()
    assert len(agent.logs) == 0
    assert agent.last_offer == 0
