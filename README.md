# Agent Workflow Engine

A clean, backend-only Python workflow engine using FastAPI. This system allows defining nodes, edges, and shared state to execute agentic workflows.

## Implemented Workflow
[cite_start]I chose **Option A: Code Review Mini-Agent**[cite: 45].
- **Nodes:** Extracts functions, detects issues, and auto-fixes code.
- [cite_start]**Looping:** If issues are found, it loops between detection and suggestion until the code passes the quality gate[cite: 50].
- [cite_start]**State:** Maintains a shared dictionary containing the code, issues list, and fix attempts[cite: 17].

## How to Run

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   
2. **Start the Server**
   uvicorn app.main:app --reload

3. **Open Documentation**
   Go to http://127.0.0.1:8000/docs to test the API interactively

## How to Run Testing the API

1. Step 1: Create the Graph

Send a POST request to /graph/create with this the following code:

{
  "nodes": [
    {"name": "extract", "function": "extract"},
    {"name": "detect", "function": "detect"},
    {"name": "suggest", "function": "suggest"}
  ],
  "edges": [
    {"from_node": "extract", "to_node": "detect"}
  ],
  "start_node": "extract"
}

**Note the graph id.**

2. Step 2: Run the Workflow

Send a POST request to /graph/run using the graph_id returned from Step 1.


{
  "graph_id": "YOUR_GRAPH_ID_HERE",
  "initial_state": {
    "code": "def test():\n    print(broken)"
  }
}


## Future Improvements
If I had more time, I would add:

**Persistent Storage:** currently, graphs are stored in memory. I would add SQLite support to persist workflow history.

**Async Tool Execution:** For heavier tasks (like LLM calls), I would ensure non-blocking execution using full async patterns.

**Dynamic Conditions:** Currently, the loop logic is hardcoded for the demo. I would expand the API to accept conditional edges via JSON payload.