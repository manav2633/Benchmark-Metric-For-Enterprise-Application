from src.agent import BaseAgent
from typing import Dict, Any, Optional

PROMPT_TEMPLATES = {
    "procurement": """[LangGraph State] Procurement Negotiation
State: {state}
Goal: {goal}
Graph Node: decision_maker
Next action:""",
    
    "routing": """[LangGraph State] Route Planning
Current: {location}
Target: {destination}
Graph Node: path_optimizer
Optimal path:""",
    
    "ticket_triage": """[LangGraph State] Ticket Classification
Ticket: {ticket}
Graph Node: classifier
Classification:"""
}

MOCK_RESPONSES = {
    "procurement": {"action": "accept", "final_price": 90, "graph_state": "completed"},
    "routing": {"action": "execute", "waypoints": ["A", "B", "C"], "graph_state": "in_transit"},
    "ticket_triage": {"action": "auto_resolve", "solution": "password_reset_link", "graph_state": "resolved"}
}

class LangGraphAdapter(BaseAgent):
    """LangGraph agent adapter with mock/llm modes."""

    def __init__(self, name: str, role: str, goal: str, tools: list,
                 mode: str = "mock", llm_client: Optional[Any] = None):
        super().__init__(name, role, goal, tools)
        self.mode = mode
        self.llm_client = llm_client
        self.token_count = 0
        self.cost = 0.0
        self.graph_state = {}
        self.agent_type = self._infer_type(role)

    def _infer_type(self, role: str) -> str:
        role_lower = role.lower()
        if "procurement" in role_lower or "buyer" in role_lower:
            return "procurement"
        elif "routing" in role_lower or "logistics" in role_lower:
            return "routing"
        elif "support" in role_lower or "ticket" in role_lower:
            return "ticket_triage"
        return "procurement"

    def observe(self, state: Dict[str, Any]) -> Dict[str, Any]:
        self.graph_state.update(state)
        return state

    def plan(self, observation: Dict[str, Any]) -> str:
        if self.mode == "mock":
            return f"langgraph_mock_{self.agent_type}"
        
        prompt = self._build_prompt(observation)
        
        if self.llm_client:
            response = self.llm_client.generate(prompt)
            self._update_accounting(response)
            return response.get("text", "")
        
        return "langgraph_llm_placeholder"

    def act(self, action_plan: str, env: Any = None) -> Dict[str, Any]:
        if self.mode == "mock":
            return MOCK_RESPONSES.get(self.agent_type, {"output": "LangGraph mock"})
        
        return {"output": action_plan, "mode": "llm", "framework": "langgraph", "state": self.graph_state}

    def _build_prompt(self, observation: Dict[str, Any]) -> str:
        template = PROMPT_TEMPLATES.get(self.agent_type, "State: {state}")
        return template.format(
            state=observation,
            goal=self.goal,
            location=observation.get("current_location", "unknown"),
            destination=observation.get("destination", "unknown"),
            ticket=observation.get("ticket", "")
        )

    def _update_accounting(self, response: Dict[str, Any]):
        self.token_count += response.get("token_count", 0)
        self.cost += (response.get("token_count", 0) / 1000) * 0.001

    def get_metrics(self) -> Dict[str, Any]:
        return {"tokens": self.token_count, "cost_usd": self.cost, "graph_state": self.graph_state}

    def reset(self):
        super().reset()
        self.token_count = 0
        self.cost = 0.0
        self.graph_state = {}
