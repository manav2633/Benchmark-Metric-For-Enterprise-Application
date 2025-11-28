"""
Utility functions for the Enterprise MAS Bench project.

CLI Usage Examples:
    # Seed all random generators
    from src.utils import seed_all
    seed_all(42)
    
    # Write results to file
    from src.utils import write_results
    write_results("results/output.json", {"metric": 0.95})
    
    # Setup structured logging
    from src.utils import setup_json_logging
    logger = setup_json_logging("experiment.log")
    logger.info("Experiment started", extra={"step": 1})
"""

import logging
import json
import random
import os
from typing import Dict, Any, Optional
from datetime import datetime

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

def seed_all(seed: int):
    """
    Seed all random number generators for reproducibility.
    
    Args:
        seed: Random seed value
        
    Example:
        seed_all(42)
    """
    random.seed(seed)
    if HAS_NUMPY:
        np.random.seed(seed)

def validate_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> bool:
    """
    Validate data against a JSON schema.
    
    Args:
        data: Data to validate
        schema: JSON schema
        
    Returns:
        True if valid
        
    Raises:
        ValidationError if invalid
        
    Example:
        schema = {"type": "object", "properties": {"name": {"type": "string"}}}
        validate_schema({"name": "test"}, schema)
    """
    try:
        from jsonschema import validate
        validate(instance=data, schema=schema)
        return True
    except ImportError:
        # If jsonschema not installed, skip validation
        return True

def setup_json_logging(log_file: Optional[str] = None) -> logging.Logger:
    """
    Setup structured JSON logging.
    
    Args:
        log_file: Optional path to log file for line-delimited JSON output
        
    Returns:
        Configured logger
        
    Example:
        logger = setup_json_logging("experiment.log")
        logger.info("Event", extra={"metric": 0.95})
    """
    logger = logging.getLogger("json_logger")
    logger.setLevel(logging.INFO)
    
    if log_file:
        handler = logging.FileHandler(log_file)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
    
    return logger

class JSONFormatter(logging.Formatter):
    """Custom formatter for line-delimited JSON logging."""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name
        }
        
        # Add extra fields
        if hasattr(record, 'step'):
            log_data['step'] = record.step
        if hasattr(record, 'metric'):
            log_data['metric'] = record.metric
            
        return json.dumps(log_data)

def write_results(path: str, results: Dict[str, Any]):
    """
    Write results dictionary to JSON file.
    
    Args:
        path: Output file path
        results: Results dictionary
        
    Example:
        write_results("results/metrics.json", {"accuracy": 0.95})
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(results, f, indent=2, default=str)

def load_env_vars():
    """Load environment variables from .env file."""
    from dotenv import load_dotenv
    load_dotenv()
