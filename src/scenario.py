from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ValidationError
import json
import logging
import random
import copy

logger = logging.getLogger(__name__)

class AgentConfig(BaseModel):
    """Configuration for an agent in the scenario."""
    name: str
    role: str
    goal: str
    framework: str = "custom"  # langgraph, crewai, custom
    tools: List[str] = []

class TaskConfig(BaseModel):
    """Configuration for a task within the scenario."""
    id: str
    description: str
    assigned_to: Optional[str] = None
    dependencies: List[str] = []

class DisruptionConfig(BaseModel):
    """Configuration for a potential disruption."""
    type: str
    target_agent: Optional[str] = None
    probability: float = 0.0
    params: Dict[str, Any] = {}

class Scenario(BaseModel):
    """Definition of a benchmark scenario."""
    id: str
    name: str
    description: str
    agents: List[AgentConfig]
    tasks: List[TaskConfig] = []
    constraints: List[str] = []
    disruptions: List[DisruptionConfig] = []
    metadata: Dict[str, Any] = {}
    max_steps: int = 50
    success_criteria: Dict[str, Any] = {}

    @classmethod
    def load(cls, path: str) -> 'Scenario':
        """Load a scenario from a JSON file."""
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            return cls(**data)
        except ValidationError as e:
            logger.error(f"Schema validation failed for {path}: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to load scenario from {path}: {e}")
            raise

    def validate(self):
        """Validate the scenario instance logic."""
        # Check if agent names are unique
        agent_names = [a.name for a in self.agents]
        if len(agent_names) != len(set(agent_names)):
            raise ValueError("Agent names must be unique.")
        
        # Check if task assignments are valid
        for task in self.tasks:
            if task.assigned_to and task.assigned_to not in agent_names:
                raise ValueError(f"Task {task.id} assigned to unknown agent {task.assigned_to}")

    def sample_instance(self, seed: int) -> 'Scenario':
        """
        Create a deterministic variation of the scenario based on a seed.
        This can expand parameters like number of agents or tasks if defined in metadata.
        """
        random.seed(seed)
        instance = copy.deepcopy(self)
        
        # Example expansion logic based on metadata parameters
        # If metadata contains "agent_multiplier", duplicate agents
        multiplier = instance.metadata.get("agent_multiplier", 1)
        if multiplier > 1:
            original_agents = list(instance.agents)
            instance.agents = []
            for i in range(multiplier):
                for agent in original_agents:
                    new_agent = agent.model_copy()
                    new_agent.name = f"{agent.name}_{i+1}"
                    instance.agents.append(new_agent)
        
        # Adjust disruption probabilities deterministically
        for disruption in instance.disruptions:
            # Add some noise to probability based on seed
            noise = random.uniform(-0.1, 0.1)
            disruption.probability = max(0.0, min(1.0, disruption.probability + noise))

        return instance
