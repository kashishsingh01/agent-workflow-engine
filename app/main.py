# app/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import uvicorn
from .models import WorkflowState
from .engine import Graph, Executor
from .storage import graphs, runs, generate_graph_id, generate_run_id
from .workflows.code_review import (
    extract_functions,
    check_complexity,
    detect_basic_issues,
    suggest_improvements,
)

app = FastAPI(title="AI Workflow Engine", description="Simple agent workflow engine")

class GraphCreateRequest(BaseModel):
    """Request model for creating a graph."""
    nodes: Dict[str, str]  # node_name: function_name (must match pre-defined)
    edges: Dict[str, str]
    branches: Dict[str, Dict[str, Any]] = {}  # e.g., {"node": {"condition_key": "quality_score", "operator": ">=", "threshold": 0.8, "true_node": "A", "false_node": "B"}}
    loops: Dict[str, Dict[str, Any]] = {}     # e.g., {"node": {"condition_key": "quality_score", "threshold": 0.8, "max_iterations": 5}}

class RunRequest(BaseModel):
    """Request model for running a graph."""
    graph_id: str
    initial_state: Dict[str, Any]
    start_node: str = "extract"  # Default start for sample

# Pre-defined node mapping for the sample workflow
NODE_MAPPING = {
    "extract": extract_functions,
    "check_complexity": check_complexity,
    "detect_issues": detect_basic_issues,
    "suggest_improvements": suggest_improvements,
}

@app.post("/graph/create", response_model=Dict[str, str])
def create_graph(request: GraphCreateRequest):
    """Create a new workflow graph and return its ID."""
    try:
        # Map string node names to actual functions
        nodes = {}
        for node_name, func_name in request.nodes.items():
            if func_name not in NODE_MAPPING:
                raise ValueError(f"Unknown node function: {func_name}")
            nodes[node_name] = NODE_MAPPING[func_name]

        graph = Graph(
            nodes=nodes,
            edges=request.edges,
            branches=request.branches,
            loops=request.loops,
        )
        graph_id = generate_graph_id()
        graphs[graph_id] = graph
        return {"graph_id": graph_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/graph/run")
def run_graph(request: RunRequest):
    """Run a workflow graph and return final state and log."""
    if request.graph_id not in graphs:
        raise HTTPException(status_code=404, detail="Graph not found")

    try:
        state = WorkflowState(**request.initial_state)
        executor = Executor(graphs[request.graph_id])
        final_state = executor.run(state, start_node=request.start_node)
        run_id = generate_run_id()
        runs[run_id] = final_state
        return {
            "run_id": run_id,
            "final_state": final_state.model_dump(),
            "execution_log": final_state.log,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph/state/{run_id}", response_model=Dict[str, Any])
def get_run_state(run_id: str):
    """Get the state of an ongoing or completed run."""
    if run_id not in runs:
        raise HTTPException(status_code=404, detail="Run not found")
    return runs[run_id].model_dump()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)