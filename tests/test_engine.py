import asyncio
from app.engine.engine import Engine
from app.persistence import InMemoryRepo
from app.workflows.code_review import CODE_REVIEW_GRAPH

async def run_once():
    repo = InMemoryRepo()
    engine = Engine(repo)
    graph = CODE_REVIEW_GRAPH
    run_id = engine.start_run(graph, {"code": "def foo():\n    pass\n", "quality_threshold": 0.0})
    await engine.wait_for_run(run_id)
    run = repo.get_run(run_id)
    assert run.status == "completed"

def test_run():
    asyncio.run(run_once())
