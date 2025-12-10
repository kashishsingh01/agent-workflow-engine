# app/tools.py
from typing import Dict, Callable, Any

class ToolRegistry:
    """Simple registry for tools (Python functions) that nodes can call."""
    def __init__(self):
        self.tools: Dict[str, Callable] = {}

    def register(self, name: str, tool: Callable):
        """Register a tool by name."""
        self.tools[name] = tool

    def get(self, name: str) -> Callable:
        """Retrieve a tool by name."""
        if name not in self.tools:
            raise ValueError(f"Tool '{name}' not registered.")
        return self.tools[name]

# Global registry instance
registry = ToolRegistry()

# Pre-register example tool for code review workflow
def detect_smells(code: str) -> Dict[str, Any]:
    """Rule-based detection of code smells (e.g., long lines)."""
    lines = code.split('\n')
    issues_count = sum(1 for line in lines if len(line.strip()) > 80)
    severity = "high" if issues_count > 5 else "low"
    return {"issues_count": issues_count, "severity": severity}

registry.register("detect_smells", detect_smells)