from fastapi import FastAPI
from app.api.routes_graph import router as graph_router
from app.api.routes_ws import router as ws_router
app = FastAPI()
app.include_router(graph_router)
app.include_router(ws_router)
