from src.agent import BaseAgent
from typing import Dict, Any, Optional

PROMPT_TEMPLATES = {
    "procurement": """You are a procurement agent negotiating a deal.
Current state: {state}
Your goal: {goal}
Provide your next action (offer/accept/reject):""",
    
    "routing": """You are a logistics routing agent.
Current location: {location}
Destination: {destination}
Route options: {options}
Choose optimal route:""",
    
    "ticket_triage": """You are an IT support agent triaging tickets.
Ticket: {ticket}
Classify urgency and suggest resolution:"""
}

MOCK_RESPONSES = {
    "procurement": {"action": "offer", "amount": 95, "reasoning": "Market-based offer"},
    "routing": {"action": "route", "path": ["A", "B", "C"], "eta": 120},
    "ticket_triage": {"action": "resolve", "category": "password_reset", "priority": "medium"}
}

class CustomAdapter(BaseAgent):
    """Enhanced custom agent adapter with mock/llm modes."""

    def __init__(self, name: str, role: str, goal: str, tools: list, 
                 mode: str = "mock", llm_client: Optional[Any] = None):
        super().__init__(name, role, goal, tools)
        self.mode = mode
        self.llm_client = llm_client
        self.token_count = 0
        self.cost = 0.0
        
        # Determine agent type from role
        self.agent_type = self._infer_type(role)

    def _infer_type(self, role: str) -> str:
        """Infer agent type from role string."""
        role_lower = role.lower()
        if "procurement" in role_lower or "buyer" in role_lower:
            return "procurement"
        elif "routing" in role_lower or "logistics" in role_lower:
            return "routing"
        elif "support" in role_lower or "ticket" in role_lower:
            return "ticket_triage"
        return "procurement"  # Default

    def observe(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return state

    def plan(self, observation: Dict[str, Any]) -> str:
        """Generate plan using mock or llm mode."""
        if self.mode == "mock":
            return f"mock_action_{self.agent_type}"
        
        # LLM mode
        prompt = self._build_prompt(observation)
        
        if self.llm_client:
            # Call injected LLM client
            response = self.llm_client.generate(prompt)
            self._update_accounting(response)
            return response.get("text", "")
        
        return "llm_placeholder"

    def act(self, action_plan: str, env: Any = None) -> Dict[str, Any]:
        """Execute action based on plan."""
        if self.mode == "mock":
            return MOCK_RESPONSES.get(self.agent_type, {"output": "Mock response"})
        
        # Parse LLM response and convert to action
        return {"output": action_plan, "mode": "llm"}

    def _build_prompt(self, observation: Dict[str, Any]) -> str:
        """Build prompt from template."""
        template = PROMPT_TEMPLATES.get(self.agent_type, "State: {state}")
        return template.format(
            state=observation,
            goal=self.goal,
            location=observation.get("current_location", "unknown"),
            destination=observation.get("destination", "unknown"),
            options=observation.get("route_options", []),
            ticket=observation.get("ticket", "")
        )

    def _update_accounting(self, response: Dict[str, Any]):
        """Update token and cost accounting."""
        self.token_count += response.get("token_count", 0)
        # Assume $0.001 per 1000 tokens
        self.cost += (response.get("token_count", 0) / 1000) * 0.001

    def get_metrics(self) -> Dict[str, Any]:
        """Return token usage and cost metrics."""
        return {
            "tokens": self.token_count,
            "cost_usd": self.cost
        }

    def reset(self):
        super().reset()
        self.token_count = 0
        self.cost = 0.0
