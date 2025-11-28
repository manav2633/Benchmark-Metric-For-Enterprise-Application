import logging
import random
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

from src.scenario import Scenario, AgentConfig
from src.agent import BaseAgent, HeuristicProcurementAgent, HeuristicRoutingAgent, HeuristicSupportAgent
from src.adapters.custom_adapter import CustomAdapter
from src.disruption import DisruptionSimulator

logger = logging.getLogger(__name__)

class Coordinator:
    """Orchestrates the scenario execution."""

    def __init__(self, scenario: Scenario, seed: int = 42):
        self.scenario = scenario
        self.seed = seed
        random.seed(seed)
        
        self.agents: Dict[str, BaseAgent] = {}
        self.env_state: Dict[str, Any] = {}
        self.history: List[Dict[str, Any]] = []
        
        self.disruption_simulator = DisruptionSimulator(scenario.disruptions, seed=seed)
        
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize agents based on scenario config."""
        for agent_config in self.scenario.agents:
            agent = self._create_agent(agent_config)
            self.register_agent(agent)

    def _create_agent(self, config: AgentConfig) -> BaseAgent:
        """Factory method to create agents."""
        # Simple factory logic for now
        if config.framework == "custom":
            # Map roles/names to specific heuristic implementations for demo
            if "Procurement" in config.role or "Buyer" in config.name:
                return HeuristicProcurementAgent(config.name, config.role, config.goal, config.tools)
            elif "Logistics" in config.role or "Driver" in config.name:
                return HeuristicRoutingAgent(config.name, config.role, config.goal, config.tools)
            elif "IT" in config.role or "Support" in config.name:
                return HeuristicSupportAgent(config.name, config.role, config.goal, config.tools)
            else:
                return CustomAdapter(config.name, config.role, config.goal, config.tools)
        elif config.framework == "langgraph":
             return CustomAdapter(config.name, config.role, config.goal, config.tools)
        elif config.framework == "crewai":
             return CustomAdapter(config.name, config.role, config.goal, config.tools)
        else:
            logger.warning(f"Unknown framework {config.framework}, using CustomAdapter")
            return CustomAdapter(config.name, config.role, config.goal, config.tools)

    def register_agent(self, agent: BaseAgent):
        """Register an agent with the coordinator."""
        if agent.name in self.agents:
            raise ValueError(f"Agent {agent.name} already registered.")
        self.agents[agent.name] = agent
        logger.info(f"Registered agent: {agent.name}")

    def run(self, mode: str = "synchronous") -> List[Dict[str, Any]]:
        """Run the scenario loop."""
        logger.info(f"Starting scenario: {self.scenario.name} (Mode: {mode})")
        
        for step in range(self.scenario.max_steps):
            logger.info(f"--- Step {step + 1} ---")
            
            step_results = {}
            if mode == "synchronous":
                step_results = self._step_synchronous(step)
            else:
                raise NotImplementedError(f"Mode {mode} not implemented")
            
            self.history.append({
                "step": step + 1,
                "timestamp": datetime.now().isoformat(),
                "results": step_results,
                "env_state": self.env_state.copy()
            })
            
            # Check success criteria (placeholder)
            if self._check_completion():
                logger.info("Scenario completion criteria met.")
                break
                
        logger.info("Scenario complete")
        return self.history

    def _step_synchronous(self, step: int) -> Dict[str, Any]:
        """Execute a single synchronous step for all agents."""
        step_outputs = {}
        
        # 1. Update Environment (Apply disruptions)
        events = self.disruption_simulator.check_and_apply(step, self.env_state, self.agents)
        if events:
            step_outputs["events"] = events
        
        # 2. Agent Cycle
        for name, agent in self.agents.items():
            # Check if agent is unresponsive
            if getattr(agent, "is_unresponsive", False):
                step_outputs[name] = {"status": "unresponsive"}
                continue

            # Construct observation from shared env state + private messages
            # For now, just pass the whole env state
            try:
                # Pass broken_down state if applicable (hack for heuristic agent)
                if getattr(agent, "broken_down", False):
                     self.env_state["vehicle_status"] = "broken"

                result = agent.step(self.env_state)
                step_outputs[name] = result
                
                # Update env state based on action (simplified)
                if result:
                    self._update_env(result)
                    
            except Exception as e:
                logger.error(f"Error in agent {name}: {e}")
                step_outputs[name] = {"error": str(e)}
                
        return step_outputs

    def _update_env(self, result: Dict[str, Any]):
        """Update environment state based on agent action."""
        # Very simple reducer logic
        for key, value in result.items():
            if key != "action": # Don't store the action verb itself as state
                self.env_state[key] = value
                
        # Handle specific action side-effects
        if result.get("action") == "offer":
            self.env_state["last_offer"] = result.get("amount")

    def _check_completion(self) -> bool:
        """Check if scenario goals are met."""
        # Placeholder logic
        return False
