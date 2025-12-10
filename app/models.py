from typing import Dict, Any, List
from pydantic import BaseModel

class WorkflowState(BaseModel):
    """Shared state that flows between nodes in the workflow."""
    data: Dict[str, Any] = {}
    quality_score: float = 0.0
    issues: List[str] = []
    log: List[str] = []