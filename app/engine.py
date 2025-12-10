# app/engine.py
from typing import Dict, Callable, Any, List
from .models import WorkflowState
from .tools import registry

class Graph:
    """Represents a workflow graph with nodes, edges, branches, and loops."""
    def __init__(
        self,
        nodes: Dict[str, Callable[[WorkflowState], WorkflowState]],
        edges: Dict[str, str],
        branches: Dict[str, Dict[str, Any]] = None,
        loops: Dict[str, Dict[str, Any]] = None,
    ):
        self.nodes = nodes
        self.edges = edges or {}
        self.branches = branches or {}
        self.loops = loops or {}

class Executor:
    """Executes a graph workflow on a given state."""
    def __init__(self, graph: Graph):
        self.graph = graph
        self.current_node: str = None
        self.execution_log: List[str] = []

    def run(self, initial_state: WorkflowState, start_node: str = "start") -> WorkflowState:
        """Run the workflow from the start node."""
        self.current_node = start_node
        state = initial_state
        visited_nodes: List[str] = []
        max_iterations: Dict[str, int] = {node: 0 for node in self.graph.loops.keys()}

        while self.current_node and self.current_node in self.graph.nodes:
            node_name = self.current_node
            visited_nodes.append(node_name)
            max_iterations[node_name] = max_iterations.get(node_name, 0) + 1

            try:
                # Execute the node
                state = self.graph.nodes[node_name](state)
                log_entry = f"Executed node '{node_name}': {state.data.get('summary', 'Completed')}"
                state.log.append(log_entry)
                self.execution_log.append(log_entry)
            except Exception as e:
                error_log = f"Error in node '{node_name}': {str(e)}"
                state.log.append(error_log)
                self.execution_log.append(error_log)
                break

            # Check for loop
            if node_name in self.graph.loops:
                loop_config = self.graph.loops[node_name]
                condition_key = loop_config["condition_key"]
                threshold = loop_config["threshold"]
                max_iters = loop_config.get("max_iterations", 10)

                if max_iterations[node_name] >= max_iters:
                    state.log.append(f"Max iterations ({max_iters}) reached for loop at '{node_name}'")
                    break

                value = getattr(state, condition_key)
                if self._evaluate_condition(value, ">=", threshold):
                    state.log.append(f"Loop condition met for '{node_name}' (value {value} >= {threshold})")
                    # Proceed to next edge after loop
                    if node_name in self.graph.edges:
                        self.current_node = self.graph.edges[node_name]
                    else:
                        self.current_node = None
                    continue

                # Continue looping
                continue

            # Check for branch
            if node_name in self.graph.branches:
                branch_config = self.graph.branches[node_name]
                condition_key = branch_config["condition_key"]
                op = branch_config.get("operator", ">=")
                threshold = branch_config["threshold"]
                true_node = branch_config["true_node"]
                false_node = branch_config["false_node"]

                value = getattr(state, condition_key)
                if self._evaluate_condition(value, op, threshold):
                    self.current_node = true_node
                else:
                    self.current_node = false_node
                continue

            # Follow default edge
            self.current_node = self.graph.edges.get(node_name)
            if not self.current_node:
                break

        state.log.append("Workflow execution completed.")
        return state

    def _evaluate_condition(self, value: Any, operator: str, threshold: Any) -> bool:
        """Evaluate a simple condition."""
        if operator == ">=":
            return value >= threshold
        elif operator == ">":
            return value > threshold
        elif operator == "<=":
            return value <= threshold
        elif operator == "<":
            return value < threshold
        elif operator == "==":
            return value == threshold
        raise ValueError(f"Unsupported operator: {operator}")