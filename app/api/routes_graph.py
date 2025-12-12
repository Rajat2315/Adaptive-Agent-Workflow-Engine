from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.engine.models import GraphSpec
from app.engine.engine import EngineSingleton, Engine
from app.persistence import InMemoryRepo

engine = Engine(InMemoryRepo())
router = APIRouter(prefix="/graph")

class CreateGraphRequest(BaseModel):
    name: str
    nodes: Dict[str, Dict[str, Any]]
    edges: Dict[str, Any]
    start_node: str

class RunRequest(BaseModel):
    graph_id: str
    initial_state: Optional[Dict[str, Any]] = {}

@router.post("/create")
async def create_graph(payload: CreateGraphRequest):
    spec = GraphSpec.model_validate({
        "name": payload.name,
        "nodes": payload.nodes,
        "edges": payload.edges,
        "start_node": payload.start_node,
    })
    graph_id = engine.repo.create_graph(spec)
    return {"graph_id": graph_id}

@router.post("/run")
async def run_graph(payload: RunRequest, background_tasks: BackgroundTasks, wait: bool = Query(False)):
    graph = engine.repo.get_graph(payload.graph_id)
    if not graph:
        raise HTTPException(status_code=404, detail="graph not found")
    run_id = engine.start_run(graph, payload.initial_state)
    if wait:
        result = await engine.wait_for_run(run_id)
        return result
    return {"run_id": run_id, "status": "running"}

@router.get("/state/{run_id}")
async def get_state(run_id: str):
    run = engine.repo.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return run
