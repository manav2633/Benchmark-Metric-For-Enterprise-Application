from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class ScenarioParameters(BaseModel):
    """Parameters for a scenario."""
    param_a: int
    param_b: str

class Scenario(BaseModel):
    """Definition of a research scenario."""
    id: str
    name: str
    parameters: ScenarioParameters

class ScenarioResult(BaseModel):
    """Result of a scenario execution."""
    scenario_id: str
    status: str
    output: Dict[str, Any]
    error: Optional[str] = None
