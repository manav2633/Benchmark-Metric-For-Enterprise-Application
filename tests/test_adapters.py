import pytest
from src.adapters.custom_adapter import CustomAdapter
from src.adapters.crewai_adapter import CrewAIAdapter
from src.adapters.langgraph_adapter import LangGraphAdapter

def test_custom_adapter_mock_mode():
    """Test custom adapter in mock mode."""
    agent = CustomAdapter("Buyer", "Procurement Officer", "Buy cheap", [], mode="mock")
    
    result = agent.step({"market_price": 100})
    assert result["action"] in ["offer", "negotiate", "accept", "reject"]
    assert "reasoning" in result or "amount" in result
    
    metrics = agent.get_metrics()
    assert metrics["tokens"] == 0  # No LLM calls in mock mode
    assert metrics["cost_usd"] == 0.0

def test_crewai_adapter_mock_mode():
    """Test CrewAI adapter in mock mode."""
    agent = CrewAIAdapter("Sales", "Sales Rep", "Maximize profit", [], mode="mock")
    
    result = agent.step({"current_offer": 80})
    assert "action" in result
    
    metrics = agent.get_metrics()
    assert metrics["tokens"] == 0

def test_langgraph_adapter_mock_mode():
    """Test LangGraph adapter in mock mode."""
    agent = LangGraphAdapter("Router", "Logistics Manager", "Optimize route", [], mode="mock")
    
    result = agent.step({"current_location": "A", "destination": "Z"})
    assert "action" in result
    
    metrics = agent.get_metrics()
    assert "graph_state" in metrics

def test_adapter_prompt_templates():
    """Test that adapters use appropriate prompt templates."""
    agent = CustomAdapter("Support", "IT Specialist", "Resolve tickets", [], mode="llm")
    
    # Build a prompt (without calling LLM)
    observation = {"ticket": "I forgot my password"}
    prompt = agent._build_prompt(observation)
    
    assert "password" in prompt.lower()
    assert "ticket" in prompt.lower()

def test_adapter_token_accounting():
    """Test token accounting with mock LLM client."""
    class MockLLMClient:
        def generate(self, prompt):
            return {"text": "Mock response", "token_count": 150}
    
    agent = CustomAdapter("Buyer", "Procurement", "Buy", [], mode="llm", llm_client=MockLLMClient())
    agent.step({})
    
    metrics = agent.get_metrics()
    assert metrics["tokens"] == 150
    assert metrics["cost_usd"] > 0

def test_adapter_reset():
    """Test that reset clears token accounting."""
    class MockLLMClient:
        def generate(self, prompt):
            return {"text": "Response", "token_count": 100}
    
    agent = CustomAdapter("Test", "Role", "Goal", [], mode="llm", llm_client=MockLLMClient())
    agent.step({})
    
    assert agent.get_metrics()["tokens"] == 100
    
    agent.reset()
    assert agent.get_metrics()["tokens"] == 0
