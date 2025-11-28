from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import logging
from pydantic import BaseModel, Field
from datetime import datetime

logger = logging.getLogger(__name__)

class RunLog(BaseModel):
    """Structured log for a single agent step."""
    agent_name: str
    step: int
    timestamp: datetime = Field(default_factory=datetime.now)
    observation: Dict[str, Any]
    plan: str
    action: Dict[str, Any]
    outcome: Dict[str, Any]

class BaseAgent(ABC):
    """Abstract base class for agents."""

    def __init__(self, name: str, role: str, goal: str, tools: List[str]):
        self.name = name
        self.role = role
        self.goal = goal
        self.tools = tools
        self.logs: List[RunLog] = []
        self.current_step = 0

    @abstractmethod
    def observe(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process environment state into an observation."""
        pass

    @abstractmethod
    def plan(self, observation: Dict[str, Any]) -> str:
        """Decide on the next course of action."""
        pass

    @abstractmethod
    def act(self, action_plan: str, env: Any = None) -> Dict[str, Any]:
        """Execute the planned action."""
        pass

    def communicate(self, msg: str) -> str:
        """Send/receive messages."""
        return f"{self.name} says: {msg}"

    def step(self, state: Dict[str, Any], env: Any = None) -> Dict[str, Any]:
        """Execute a full step cycle."""
        self.current_step += 1
        obs = self.observe(state)
        plan = self.plan(obs)
        result = self.act(plan, env)
        
        log = RunLog(
            agent_name=self.name,
            step=self.current_step,
            observation=obs,
            plan=plan,
            action={"type": "step_execution", "plan": plan},
            outcome=result
        )
        self.logs.append(log)
        return result

    @abstractmethod
    def reset(self):
        """Reset the agent state."""
        self.logs = []
        self.current_step = 0

class HeuristicProcurementAgent(BaseAgent):
    """Deterministic agent for procurement negotiation."""
    
    def __init__(self, name: str, role: str, goal: str, tools: List[str], strategy: str = "aggressive"):
        super().__init__(name, role, goal, tools)
        self.strategy = strategy
        self.last_offer = 0

    def observe(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "market_price": state.get("market_price", 100), 
            "counter_offer": state.get("last_offer")
        }

    def plan(self, observation: Dict[str, Any]) -> str:
        if observation["counter_offer"] is None:
            return "make_initial_offer"
        return "counter_offer"

    def act(self, action_plan: str, env: Any = None) -> Dict[str, Any]:
        if action_plan == "make_initial_offer":
            offer = 80 if self.strategy == "aggressive" else 90
            self.last_offer = offer
            return {"action": "offer", "amount": offer}
        elif action_plan == "counter_offer":
            # Simple concession
            self.last_offer += 5
            return {"action": "offer", "amount": self.last_offer}
        return {}

    def reset(self):
        super().reset()
        self.last_offer = 0

class HeuristicRoutingAgent(BaseAgent):
    """Deterministic agent for logistics routing."""
    
    def __init__(self, name: str, role: str, goal: str, tools: List[str]):
        super().__init__(name, role, goal, tools)
        self.current_location = "Hub_A"

    def observe(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "current_location": self.current_location,
            "destination": state.get("destination", "Hub_Z")
        }

    def plan(self, observation: Dict[str, Any]) -> str:
        if observation["current_location"] == observation["destination"]:
            return "stay"
        return "move_next"

    def act(self, action_plan: str, env: Any = None) -> Dict[str, Any]:
        if action_plan == "move_next":
            # Simplified movement logic
            self.current_location = "Hub_B" # Hardcoded next step for demo
            return {"action": "move", "new_location": self.current_location}
        return {"action": "wait"}

    def reset(self):
        super().reset()
        self.current_location = "Hub_A"

class HeuristicSupportAgent(BaseAgent):
    """Deterministic agent for IT support."""
    
    def __init__(self, name: str, role: str, goal: str, tools: List[str]):
        super().__init__(name, role, goal, tools)

    def observe(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return {"ticket_content": state.get("ticket", "")}

    def plan(self, observation: Dict[str, Any]) -> str:
        content = observation["ticket_content"].lower()
        if "password" in content:
            return "reset_password"
        elif "wifi" in content:
            return "check_network"
        return "escalate"

    def act(self, action_plan: str, env: Any = None) -> Dict[str, Any]:
        if action_plan == "reset_password":
            return {"action": "resolve", "solution": "Password reset link sent"}
        elif action_plan == "check_network":
            return {"action": "resolve", "solution": "Network settings updated"}
        return {"action": "escalate", "reason": "Unknown issue"}

    def reset(self):
        super().reset()
