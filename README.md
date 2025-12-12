# Code Review Mini-Agent

Workflow engine implemented with FastAPI. Features:
- Node-based graph execution
- Pydantic state and run records
- Tool registry with deterministic rule-based tools
- Looping, branching, timeouts, and run logs
- Async background execution and WebSocket streaming

## Quickstart

1. Install

pip install -r requirements.txt

2. Run

uvicorn app.api.main:app --reload --port 8000

3. Create graph

curl -X POST "http://localhost:8000/graph/create" -H "Content-Type: application/json" -d '{"name":"code_review_mini","nodes":{"extract":{"tool":"extract_functions"},"check_complexity":{"tool":"check_complexity"},"detect_issues":{"tool":"detect_smells"},"suggest_improvements":{"tool":"suggest_improvements","loop_until":"state.get(\'quality_score\',0) >= state.get(\'quality_threshold\',0.8)","max_iterations":5}},"edges":{"extract":["check_complexity"],"check_complexity":["detect_issues"],"detect_issues":["suggest_improvements"],"suggest_improvements":[]},"start_node":"extract"}'

4. Run graph (non-blocking)

curl -X POST "http://localhost:8000/graph/run" -H "Content-Type: application/json" -d '{"graph_id":"code_review_mini","initial_state":{"code":"def foo():\n    pass\n","quality_threshold":0.9}}'

5. Run graph (blocking, wait for completion)

curl -X POST "http://localhost:8000/graph/run?wait=true" -H "Content-Type: application/json" -d '{"graph_id":"code_review_mini","initial_state":{"code":"def foo():\n    pass\n","quality_threshold":0.0}}'

6. Poll state

curl "http://localhost:8000/graph/state/<run_id>"

7. WebSocket logs

Use a WebSocket client to connect to ws://localhost:8000/ws/logs/<run_id>

## What to improve with more time
- Replace eval with a safe expression evaluator
- Add persistent database storage
- Add authentication and access control
- Add richer sandboxing for tools
