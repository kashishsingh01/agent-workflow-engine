# app/workflows/code_review.py
"""Sample workflow: Code Review Mini-Agent (Option A). Fully rule-based."""
from typing import List
from ..models import WorkflowState
from ..tools import registry

def extract_functions(state: WorkflowState) -> WorkflowState:
    """Extract functions from provided code (rule-based simulation)."""
    code = state.data.get("code", "")
    # Simple rule: Split by 'def' and extract function names
    functions = []
    for line in code.split('\n'):
        if line.strip().startswith('def '):
            func_name = line.split('def ')[1].split('(')[0].strip()
            functions.append(func_name)
    state.data["functions"] = functions[:5]  # Limit to first 5 for simulation
    state.data["summary"] = f"Extracted {len(functions)} functions"
    return state

def check_complexity(state: WorkflowState) -> WorkflowState:
    """Check cyclomatic complexity (simulated via function length)."""
    functions = state.data.get("functions", [])
    # Dummy complexity: number of characters in function names
    complexities = [len(func) for func in functions]
    avg_complexity = sum(complexities) / max(1, len(complexities))
    state.data["complexities"] = complexities
    state.quality_score = max(0.0, 1.0 - (avg_complexity / 20.0))  # Normalize to 0-1, penalize long names
    state.data["summary"] = f"Average complexity: {avg_complexity:.2f}"
    return state

def detect_basic_issues(state: WorkflowState) -> WorkflowState:
    """Detect basic issues using registered tool."""
    code = state.data.get("code", "")
    tool_result = registry.get("detect_smells")(code)
    issues_count = tool_result["issues_count"]
    state.issues = [f"Issue {i+1}: Long line detected" for i in range(issues_count)]
    state.data["issues_data"] = tool_result
    state.quality_score -= (issues_count * 0.05)  # Penalize score
    state.quality_score = max(0.0, state.quality_score)
    state.data["summary"] = f"Detected {issues_count} issues (severity: {tool_result['severity']})"
    return state

def suggest_improvements(state: WorkflowState) -> WorkflowState:
    """Suggest rule-based improvements."""
    issues = state.issues
    suggestions = []
    for issue in issues:
        if "Long line" in issue:
            suggestions.append("Refactor long lines into multiple statements.")
        else:
            suggestions.append("General refactor: Simplify logic.")
    state.data["suggestions"] = suggestions
    state.quality_score += 0.1 * len(suggestions)  # Boost score per suggestion
    state.quality_score = min(1.0, state.quality_score)
    state.data["summary"] = f"Generated {len(suggestions)} improvement suggestions"
    return state