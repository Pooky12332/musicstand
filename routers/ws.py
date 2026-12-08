from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services.connection_manager import manager

router = APIRouter()


## Camera Websocket ##
@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
	await manager.connect(websocket)

	try:
		while True:
			await websocket.receive_text() # Keep connection alive

	except WebSocketDisconnect:
		manager.disconnect(websocket)
