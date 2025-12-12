from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

class NodeSpec(BaseModel):
    id: str
    tool: str
    condition: Optional[str] = None
    loop_until: Optional[str] = None
    max_iterations: int = 10
    timeout_seconds: int = 5

class GraphSpec(BaseModel):
    name: str
    nodes: Dict[str, Dict[str, Any]]
    edges: Dict[str, List[str]]
    start_node: str

class RunLogItem(BaseModel):
    node_id: str
    start_iso: str
    end_iso: str
    duration_ms: int
    output: Dict[str, Any] = {}
    error: Optional[str] = None

class RunRecord(BaseModel):
    run_id: str
    graph_id: str
    status: str
    state: Dict[str, Any] = Field(default_factory=dict)
    log: List[RunLogItem] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)
