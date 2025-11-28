import logging
import random
from typing import Dict, Any, List, Set
from src.scenario import DisruptionConfig
from src.agent import BaseAgent

logger = logging.getLogger(__name__)

class DisruptionSimulator:
    """Simulates disruptions during scenario execution."""

    def __init__(self, configs: List[DisruptionConfig], seed: int = 42):
        self.configs = configs
        self.seed = seed
        self.rng = random.Random(seed)
        self.active_disruptions: Set[str] = set()

    def check_and_apply(self, step: int, env_state: Dict[str, Any], agents: Dict[str, BaseAgent]) -> List[str]:
        """Check for and apply disruptions. Returns list of triggered events."""
        triggered_events = []
        
        for config in self.configs:
            # Check probability
            if self.rng.random() < config.probability:
                event_msg = self._apply_disruption(config, env_state, agents)
                if event_msg:
                    triggered_events.append(event_msg)
                    logger.warning(f"DISRUPTION TRIGGERED: {event_msg}")
        
        return triggered_events

    def _apply_disruption(self, config: DisruptionConfig, env_state: Dict[str, Any], agents: Dict[str, BaseAgent]) -> str:
        """Apply specific disruption logic."""
        if config.type == "vendor_delay":
            return self._apply_vendor_delay(config, env_state)
        elif config.type == "vehicle_breakdown":
            return self._apply_vehicle_breakdown(config, agents)
        elif config.type == "missing_logs":
            return self._apply_missing_logs(config, env_state)
        elif config.type == "agent_unresponsive":
            return self._apply_agent_unresponsive(config, agents)
        elif config.type == "api_timeout":
             # Generic delay, modeled as vendor delay for now or just a log
             return f"API Timeout: {config.params}"
        elif config.type == "traffic_delay":
             return self._apply_traffic_delay(config, env_state)
        else:
            logger.warning(f"Unknown disruption type: {config.type}")
            return ""

    def _apply_vendor_delay(self, config: DisruptionConfig, env_state: Dict[str, Any]) -> str:
        delay = config.params.get("duration", 1)
        env_state["vendor_delay"] = env_state.get("vendor_delay", 0) + delay
        return f"Vendor delivery delayed by {delay} steps."

    def _apply_traffic_delay(self, config: DisruptionConfig, env_state: Dict[str, Any]) -> str:
        factor = config.params.get("delay_factor", 1.0)
        env_state["travel_time_factor"] = factor
        return f"Traffic delay factor set to {factor}."

    def _apply_vehicle_breakdown(self, config: DisruptionConfig, agents: Dict[str, BaseAgent]) -> str:
        target = config.target_agent
        if target and target in agents:
            # We inject a special state into the agent's observation or env
            # For simplicity, we'll modify the agent object directly or env state
            # Let's modify env state which agents observe
            agents[target].broken_down = True # Hacky, better to use env state
            return f"Vehicle breakdown for agent {target}."
        return ""

    def _apply_missing_logs(self, config: DisruptionConfig, env_state: Dict[str, Any]) -> str:
        if "ticket" in env_state:
            original = env_state["ticket"]
            # Corrupt it
            env_state["ticket"] = "CORRUPTED_DATA_SEGMENT_MISSING"
            return f"Log data corrupted. Original: {original[:10]}..."
        return "Attempted to corrupt logs but no ticket data found."

    def _apply_agent_unresponsive(self, config: DisruptionConfig, agents: Dict[str, BaseAgent]) -> str:
        target = config.target_agent
        if target and target in agents:
            # Mark agent as unresponsive in a way Coordinator respects
            # We'll use a special attribute on the agent wrapper
            setattr(agents[target], "is_unresponsive", True)
            return f"Agent {target} became unresponsive."
        return ""
