import asyncio
import time
import uuid
from typing import Dict, Any, List
from datetime import datetime, timezone
from app.engine.models import RunRecord, RunLogItem, GraphSpec
from app.engine.tools import TOOLS
from app.persistence import RepoInterface

class EngineSingleton:
    _subs: Dict[str, List[asyncio.Queue]] = {}

    @classmethod
    def subscribe(cls, run_id: str) -> asyncio.Queue:
        q = asyncio.Queue()
        cls._subs.setdefault(run_id, []).append(q)
        return q

    @classmethod
    def unsubscribe(cls, run_id: str, q: asyncio.Queue):
        if run_id in cls._subs and q in cls._subs[run_id]:
            cls._subs[run_id].remove(q)

    @classmethod
    async def publish(cls, run_id: str, message: Dict[str, Any]):
        for q in list(cls._subs.get(run_id, [])):
            await q.put(message)

class Engine:
    def __init__(self, repo: RepoInterface):
        self.repo = repo
        self._tasks: Dict[str, asyncio.Task] = {}

    def start_run(self, graph: GraphSpec, initial_state: Dict[str, Any]) -> str:
        run_id = str(uuid.uuid4())
        record = RunRecord(run_id=run_id, graph_id=graph.name, status="pending", state=initial_state or {})
        self.repo.create_run(record)
        task = asyncio.create_task(self._execute(graph, run_id))
        self._tasks[run_id] = task
        return run_id

    async def wait_for_run(self, run_id: str):
        task = self._tasks.get(run_id)
        if not task:
            return self.repo.get_run(run_id)
        await task
        return self.repo.get_run(run_id)

    async def _execute(self, graph: GraphSpec, run_id: str):
        record = self.repo.get_run(run_id)
        record.status = "running"
        self.repo.update_run(record)
        queue = [graph.start_node]
        iterations: Dict[str, int] = {}
        total_steps = 0
        max_steps = 200
        try:
            while queue and total_steps < max_steps:
                node_id = queue.pop(0)
                total_steps += 1
                iterations[node_id] = iterations.get(node_id, 0) + 1
                node_spec = graph.nodes.get(node_id, {})
                tool_name = node_spec.get("tool")
                tool = TOOLS.get(tool_name)
                start = datetime.now(timezone.utc).isoformat()
                out = {}
                err = None
                dur = 0
                try:
                    if asyncio.iscoroutinefunction(tool):
                        coro = tool(record.state)
                    else:
                        coro = asyncio.to_thread(tool, record.state)
                    start_ts = time.time()
                    res = await asyncio.wait_for(coro, timeout=node_spec.get("timeout_seconds", 5))
                    dur = int((time.time() - start_ts) * 1000)
                    if isinstance(res, dict):
                        record.state.update(res)
                except Exception as e:
                    err = str(e)
                    record.status = "failed"
                    self.repo.update_run(record)
                    await EngineSingleton.publish(run_id, {"event": "error", "node": node_id, "error": err})
                    return
                end = datetime.now(timezone.utc).isoformat()
                log_item = RunLogItem(node_id=node_id, start_iso=start, end_iso=end, duration_ms=dur, output=record.state.copy(), error=err)
                record.log.append(log_item)
                record.metrics["steps"] = total_steps
                record.metrics["last_node"] = node_id
                self.repo.update_run(record)
                await EngineSingleton.publish(run_id, {"event": "step", "node": node_id, "output": record.state})
                next_nodes = graph.edges.get(node_id, [])
                loop_until = node_spec.get("loop_until")
                if loop_until:
                    condition = _eval_condition(loop_until, record.state)
                    if not condition and iterations[node_id] < node_spec.get("max_iterations", 10):
                        queue.insert(0, node_id)
                        continue
                for n in next_nodes:
                    cond = graph.nodes.get(n, {}).get("condition")
                    if cond:
                        if _eval_condition(cond, record.state):
                            queue.append(n)
                    else:
                        queue.append(n)
            if record.status != "failed":
                record.status = "completed"
                self.repo.update_run(record)
                await EngineSingleton.publish(run_id, {"event": "completed", "run_id": run_id})
        finally:
            if run_id in self._tasks:
                del self._tasks[run_id]

def _eval_condition(expr: str, state: Dict[str, Any]) -> bool:
    allowed = {"state": state}
    try:
        return bool(eval(expr, {"__builtins__": {}}, allowed))
    except Exception:
        return False
