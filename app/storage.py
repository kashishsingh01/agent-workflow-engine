# app/storage.py
import uuid
from typing import Dict
from .models import WorkflowState
from .engine import Graph

# In-memory storage
graphs: Dict[str, Graph] = {}
runs: Dict[str, WorkflowState] = {}

def generate_graph_id() -> str:
    """Generate a unique graph ID."""
    return str(uuid.uuid4())

def generate_run_id() -> str:
    """Generate a unique run ID."""
    return str(uuid.uuid4())