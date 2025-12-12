from typing import Dict, Any, Optional
from app.engine.models import GraphSpec, RunRecord

class RepoInterface:
    def create_graph(self, graph: GraphSpec) -> str:
        raise NotImplementedError
    def get_graph(self, graph_id: str) -> Optional[GraphSpec]:
        raise NotImplementedError
    def create_run(self, run: RunRecord) -> None:
        raise NotImplementedError
    def get_run(self, run_id: str) -> Optional[RunRecord]:
        raise NotImplementedError
    def update_run(self, run: RunRecord) -> None:
        raise NotImplementedError

class InMemoryRepo(RepoInterface):
    def __init__(self):
        self._graphs: Dict[str, GraphSpec] = {}
        self._runs: Dict[str, RunRecord] = {}
    def create_graph(self, graph: GraphSpec) -> str:
        graph_id = graph.name
        self._graphs[graph_id] = graph
        return graph_id
    def get_graph(self, graph_id: str) -> Optional[GraphSpec]:
        return self._graphs.get(graph_id)
    def create_run(self, run: RunRecord) -> None:
        self._runs[run.run_id] = run
    def get_run(self, run_id: str) -> Optional[RunRecord]:
        return self._runs.get(run_id)
    def update_run(self, run: RunRecord) -> None:
        self._runs[run.run_id] = run
