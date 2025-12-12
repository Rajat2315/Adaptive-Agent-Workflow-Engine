from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
from app.engine.engine import EngineSingleton

router = APIRouter()

@router.websocket("/ws/logs/{run_id}")
async def websocket_logs(websocket: WebSocket, run_id: str):
    await websocket.accept()
    q = EngineSingleton.subscribe(run_id)
    try:
        while True:
            msg = await q.get()
            await websocket.send_json(msg)
    except WebSocketDisconnect:
        EngineSingleton.unsubscribe(run_id, q)
